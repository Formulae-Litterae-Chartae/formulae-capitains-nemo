.. _es-indices:

Elasticsearch indices and aliases
=================================

Names in use
------------

``rebuild_elasticsearch_from_xml.py`` (repository ``formulae-corpora``)
writes one index per collection and generation. Searches never use the
index names directly but the aliases that point to them.

.. list-table::
   :header-rows: 1
   :widths: 35 30 35

   * - Name
     - Points to
     - Purpose
   * - ``form_lit_chart-<id>_v<N>``
     - one collection (index)
     - The data. ``N`` increases with every rebuild.
   * - ``form_lit_chart-<id>``
     - the current index of the collection
     - Search by collection (new scheme).
   * - ``form_lit_chart-formulae_collection``,
       ``form_lit_chart-chartae_collection``
     - all current indices of that type
     - Search by collection type (new scheme). The type comes from
       ``coll_type.json``; a collection without an entry counts as
       ``chartae``. Not created for ``elexicon``.
   * - ``form_lit_chart-all``
     - all current indices except ``elexicon``
     - Search in all documents (new scheme).
   * - ``form_lit_chart-backup``
     - superseded indices
     - Marks indices that the next run of the script deletes.
   * - ``<id>``, ``formulae``, ``chartae``, ``elexicon``,
       ``form_lit_chart``
     - old indices
     - Legacy aliases (old scheme). They stay on the old indices until
       the cutover (see :ref:`es-transition`).

``<id>`` is the collection ID without the prefix, for example
``flavigny``, and corresponds to the last segment of the Capitains URN.

From collection IDs to index names
----------------------------------

``advanced_query_index`` receives the IDs of the collections to search
(for example ``['flavigny', 'lorsch']``) and passes them through
``resolve_indices`` in ``Search.py``. The configuration option
``ES_INDEX_PREFIX`` decides which names result:

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Name passed in
     - ``ES_INDEX_PREFIX`` empty (old scheme)
     - ``ES_INDEX_PREFIX`` set (new scheme)
   * - collection ID (``flavigny``)
     - ``flavigny``
     - ``form_lit_chart-flavigny``
   * - ``elexicon``
     - ``elexicon``
     - ``form_lit_chart-elexicon``
   * - ``all``, ``form_lit_chart``
     - ``form_lit_chart``
     - ``form_lit_chart-all``
   * - ``formulae``
     - ``formulae``
     - ``form_lit_chart-formulae_collection``
   * - ``chartae``
     - ``chartae``
     - ``form_lit_chart-chartae_collection``
   * - ``backup`` or any name containing characters other than letters,
       digits and ``_``
     - dropped
     - dropped

* A leading ``form_lit_chart-`` is removed first, so ``flavigny`` and
  ``form_lit_chart-flavigny`` give the same result.
* If no name is left, ``advanced_query_index`` returns an empty result
  without querying. An empty index list would make Elasticsearch search
  all indices.
* If no name is given at all, ``all`` is used.
* If ``elexicon`` is among the names, only ``elexicon`` is searched, and
  with its own query type (``match`` or ``wildcard`` clauses on the
  selected field instead of span queries).

.. note::

   ``r_results`` passes the plain IDs of the individual collections
   (``corps_searched``), not the group names. For a search in
   ``formulae`` or in all collections, the request therefore names
   every collection. Should a request ever become too long for
   Elasticsearch, the group alias ``form_lit_chart-all`` can be used for
   that case. [TO BE VERIFIED: request length of an ``all`` search on
   the production server.]

The autocomplete route (``word_search_suggester``) checks the ``corpus``
argument against the known collections and the group names before it
reaches ``Search.py``.

Configuration
-------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Setting
     - Meaning
   * - ``ES_INDEX_PREFIX``
     - Empty or unset: old scheme. Any non-empty value switches to the
       new scheme. The prefix that is actually used is always
       ``form_lit_chart-``, so the value should be exactly
       ``'form_lit_chart-'``.
   * - ``ES_EXCLUDE_COLLECTIONS``
     - List of collection IDs. It is only used when a collection has no
       entry in ``COLLECTION_LABELS``: the listed collections are then
       left out of the search and the user is told which ones.
       Temporary workaround. If the setting is empty, the error is
       raised.

[TO BE COMPLETED: file in which the application configuration is
defined.]

Adding a collection
-------------------

1. Add the collection to the Capitains metadata so that it appears in
   ``formulae_collection`` or ``other_collection``.
2. Add **one line** to ``COLLECTION_LABELS`` in ``aggregations.py``:

   .. code-block:: python

      NS + 'new_collection': '<b>Place</b>: Title of the collection',

   ``CORP_MAP`` (collection to label) and the aggregation ``corpus_agg``
   are both derived from this table. The labels are the keys under which
   the templates read the aggregation buckets, so existing labels must
   not be changed. A duplicate label stops the application at start-up.
3. Rebuild the indices with ``rebuild_elasticsearch_from_xml.py``. The
   script reads the type of the collection from ``coll_type.json``;
   the file is written at the beginning of every run.

Symptoms of a missing step:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Symptom
     - Cause
   * - Log: ``No entry in COLLECTION_LABELS (aggregations.py) for: [...]``
     - Step 2 is missing. The searched collections are not in the table.
   * - Message "Unbekannte Sammlungen wurden bei der Suche ignoriert."
     - The ID in the URL is not a member of ``formulae_collection`` or
       ``other_collection`` (step 1), or it is a prefixed name. URLs use
       plain IDs.
   * - Error ``index_not_found_exception``
     - Step 3 is missing, or ``ES_INDEX_PREFIX`` is set but the new
       aliases do not exist yet.

Rebuilding the indices
----------------------

Run from the repository ``formulae-corpora``:

.. code-block:: bash

   python3 rebuild_elasticsearch_from_xml.py [ELASTICSEARCH_URL [API_KEY]]

Without arguments, the script reads ``ELASTICSEARCH_URL`` and
``ES_API_KEY`` from the environment (a ``.env`` file is loaded).

Steps
~~~~~

1. **Plan** (read-only). The collections are read from ``search/*.txt``.
   For each one, the existing indices ``form_lit_chart-<id>_v<N>`` are
   looked up and the next version number is determined. Indices tagged
   ``form_lit_chart-backup`` (or ``backup``, as used by earlier versions
   of the script) are marked for deletion.
2. **Preflight** (read-only). The script asks Elasticsearch whether the
   key has all required privileges and whether an alias name collides
   with an existing index. If something is missing, it stops with
   "Preflight failed, nothing was changed." and prints the missing
   names.
3. With ``DRY_RUN = True`` the script stops here.
4. The superseded indices are deleted.
5. The new indices are created and filled.
6. All aliases are switched in **one** request, so the change is
   all-or-nothing.
7. ``composition_places.json`` and ``place_mapping.json`` are written.

``coll_type.json`` is written at the very beginning, even in a dry run.

Switches at the top of the script
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Switch
     - Default
     - Meaning
   * - ``DRY_RUN``
     - ``True``
     - Plan and preflight only. Set to ``False`` for the real run.
   * - ``MOVE_OLD_INDICES``
     - ``False``
     - Only for the cutover, with an admin key. Removes **all** aliases
       from the old indices and tags them as backup.
   * - ``LEGACY_ALIASES``
     - ``False``
     - Only together with ``MOVE_OLD_INDICES``. Adds the legacy aliases
       to the new indices. A check in the script stops the combination
       with ``MOVE_OLD_INDICES = False``, because the same alias would
       then point to old and new indices and searches would return
       duplicates.

What a normal run does to the old generation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* The aliases inside ``form_lit_chart-*`` are removed from the old
  index and added to the new one.
* An old index that carries no alias outside ``form_lit_chart-*`` is
  tagged ``form_lit_chart-backup`` and is deleted in the **next** run.
  This also removes leftovers of aborted runs, which carry no alias.
* An old index that still carries legacy aliases is kept. Therefore the
  old frontend keeps working, but it does not see re-indexed content
  until the cutover.

Privileges
~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Key
     - Privileges
   * - rebuild script
     - ``manage`` on ``form_lit_chart-*`` (the names of indices **and**
       aliases are checked), ``create_index`` and ``write`` on the new
       indices, ``delete_index`` on superseded indices, cluster
       ``monitor`` (the script reads the cluster version).
       [TO BE VERIFIED against the role definition.]
   * - frontend
     - ``read`` on ``form_lit_chart-*``. While ``ES_INDEX_PREFIX`` is
       empty, also on the legacy names.
   * - cutover
     - ``manage`` on the unprefixed legacy names, which have no common
       prefix. Use an admin key.

The check of the script uses ``security.has_privileges`` and lists the
names that are missing. The API key is subject to the privileges of its
owner as well as to its own role descriptors.

.. _es-transition:

Switching the frontend to the new names
---------------------------------------

.. note::

   The legacy aliases, ``LEGACY_GROUPS`` in ``Search.py`` and the three
   switches of the script exist only for the transition. Remove them
   after the cutover (see below).

For each environment (development first):

1. Run the script with ``DRY_RUN = True``. If the preflight is clean,
   set ``DRY_RUN = False`` and run it again. The old frontend is not
   affected.
2. Deploy the frontend code. While ``ES_INDEX_PREFIX`` is empty it
   behaves as before.
3. Set ``ES_INDEX_PREFIX = 'form_lit_chart-'`` and restart.
4. Test a search in one collection, in all collections, in ``elexicon``
   and the autocomplete in the search box.

Rollback: unset ``ES_INDEX_PREFIX`` and restart. This works as long as
the old indices still exist.

Cutover, when all environments use the new names:

1. With an admin key, run the script once with
   ``MOVE_OLD_INDICES = True`` and ``LEGACY_ALIASES = True``. The legacy
   names then point to the new indices only.
2. Afterwards set both switches to ``False`` again. The next normal run
   deletes the old indices, because they are tagged as backup.
3. Remove the transitional code: the old scheme in ``resolve_indices``
   (``LEGACY_GROUPS``), the check of ``ES_INDEX_PREFIX``, and the
   switches and the legacy branch in the script.

Checking an alias
-----------------

.. code-block:: python

   es.indices.get_alias(index="form_lit_chart-flavigny")  # which index?
   es.count(index="form_lit_chart-flavigny")["count"]      # how many documents?

A ``404`` means that the alias does not exist, so the real run has not
happened yet (a dry run creates nothing). If a search for a word that
should be in a text finds nothing, first check that the word is in the
indexed fields of that document. The indexed fields come from the
elements ``inflected`` (``text``), ``lemmatized`` (``lemmas``),
``regest``, ``title`` and ``keywords`` of ``search/*.txt``.