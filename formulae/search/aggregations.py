"""Elasticsearch aggregation definitions for the search.

COLLECTION_LABELS is the single source of truth: it maps every collection (with the
'form_lit_chart-' prefix, as stored in the 'collection' field) to the label of its facet bucket.
`corpus_agg` is derived from it, and routes.py uses it as CORP_MAP (collection -> label).

To add a collection, add ONE line to COLLECTION_LABELS. Keep the labels unchanged
otherwise: the templates read the buckets by these keys.
"""

NS = 'form_lit_chart-'

# collection -> label of the bucket. The order is the order of the buckets in the facet.
COLLECTION_LABELS = {
    NS + 'andecavensis': '<b>Angers</b>: Angers',
    NS + 'anjou_archives': "<b>Anjou</b>: Archives d’Anjou",
    NS + 'anjou_comtes_chroniques': "<b>Anjou</b>: Chroniques des comtes d’Anjou",
    NS + 'auvergne': '<b>Auvergne</b>: Auvergne',
    NS + 'bignon': '<b>Bignon</b>: Bignon',
    NS + 'bourges': '<b>Bourges</b>: Bourges',
    NS + 'katalonien': '<b>Catalunya</b>: Katalonien',
    NS + 'chartae_latinae_x': '<b>Chartae Latinae</b>: Chartae Latinae X',
    NS + 'chartae_latinae_xi': '<b>Chartae Latinae</b>: Chartae Latinae XI',
    NS + 'chartae_latinae_xii': '<b>Chartae Latinae</b>: Chartae Latinae XII',
    NS + 'chartae_latinae_xlvi': '<b>Chartae Latinae</b>: Chartae Latinae XLVI',
    NS + 'chartae_latinae_xlvii': '<b>Chartae Latinae</b>: Chartae Latinae XLVII',
    NS + 'chartae_latinae_cxv': '<b>Chartae Latinae</b>: Chartae Latinae CXV',
    NS + 'chartae_latinae_cxvi': '<b>Chartae Latinae</b>: Chartae Latinae CXVI',
    NS + 'saint_bénigne': '<b>Dijon</b>: Saint-Bénigne de Dijon',
    NS + 'echternach': '<b>Echternach</b>: Echternach',
    NS + 'elexicon': '<b>E-Lexikon</b>',
    NS + 'flavigny': '<b>Flavigny</b>: Flavigny',
    NS + 'formulae_marculfinae': '<b>Formulae Marculfinae</b>: Formulae Marculfinae',
    NS + 'freising': '<b>Freising</b>: Freising',
    NS + 'fulda_dronke': '<b>Fulda</b>: Fulda (Dronke)',
    NS + 'fulda_stengel': '<b>Fulda</b>: Fulda (Stengel)',
    NS + 'gorze': '<b>Gorze</b>: Gorze',
    NS + 'buenden': '<b>Graubünden</b>: Bünden',
    NS + 'hersfeld': '<b>Hersfeld</b>: Hersfeld',
    NS + 'arnulfinger': '<b>Herrscherurkunden</b>: Arnulfinger',
    NS + 'langobardisch_1': '<b>Herrscherurkunden</b>: Codice Diplomatico Longobardo I',
    NS + 'langobardisch': '<b>Herrscherurkunden</b>: Codice Diplomatico Longobardo III,1',
    NS + 'karl_der_grosse': '<b>Herrscherurkunden</b>: Karl der Große',
    NS + 'karlmann_mgh': '<b>Herrscherurkunden</b>: Karlmann',
    NS + 'konrad_mgh': '<b>Herrscherurkunden</b>: Konrad',
    NS + 'lothar_2': '<b>Herrscherurkunden</b>: Lothar II.',
    NS + 'ludwig_2': '<b>Herrscherurkunden</b>: Ludwig II.',
    NS + 'ludwig_der_juengere': '<b>Herrscherurkunden</b>: Ludwig der Jüngere',
    NS + 'merowinger1': '<b>Herrscherurkunden</b>: Merowinger',
    NS + 'pippin_3': '<b>Herrscherurkunden</b>: Pippin III.',
    NS + 'rudolf_1_mgh': '<b>Herrscherurkunden</b>: Rudolf I.',
    NS + 'rudolf_2_mgh': '<b>Herrscherurkunden</b>: Rudolf II.',
    NS + 'rudolf_3': '<b>Herrscherurkunden</b>: Rudolf III.',
    NS + 'lorsch': '<b>Lorsch</b>: Lorsch',
    NS + 'luzern': '<b>Luzern</b>: Luzern',
    NS + 'marculf': '<b>Marculf</b>: Marculf',
    NS + 'mondsee': '<b>Mondsee</b>: Mondsee',
    NS + 'papsturkunden_frankreich': '<b>Papsturkunden</b>: Papsturkunden Frankreich',
    NS + 'passau': '<b>Passau</b>: Passau',
    NS + 'raetien': '<b>Rätien</b>: Rätien',
    NS + 'redon': '<b>Redon</b>: Cartulaire de Redon',
    NS + 'regensburg': '<b>Regensburg</b>: Regensburg',
    NS + 'mittelrheinisch': '<b>Rheinland</b>: Mittelrheinisch',
    NS + 'rheinisch': '<b>Rheinland</b>: Rheinisch',
    NS + 'salzburg': '<b>Salzburg</b>: Salzburg',
    NS + 'schaeftlarn': '<b>Schäftlarn</b>: Schäftlarn',
    NS + 'sens': '<b>Sens</b>: Sens',
    NS + 'fsb': '<b>FSB</b>: Formulae Salicae Bignonianae',
    NS + 'fsm': '<b>FSM</b>: Formulae Salicae Merkelianae',
    NS + 'stavelot_malmedy': '<b>Stavelot/Malmedy</b>: Stavelot-Malmedy',
    NS + 'stgallen': '<b>St. Gallen</b>: St. Gallen',
    NS + 'marmoutier_barthelemy': "<b>Touraine</b>: Accensement d'une vigne de Marmoutier",
    NS + 'bonneval_marmoutier': '<b>Touraine</b>: Accord entre Bonneval et Marmoutier',
    NS + 'telma_cormery': '<b>Touraine</b>: Cormery (TELMA)',
    NS + 'cartier_1841': '<b>Touraine</b>: Accomodement entre Marmoutier et S.-Martin',
    NS + 'eudes': '<b>Touraine</b>: Eudes',
    NS + 'tours_st_julien_fragments': '<b>Touraine</b>: Fragments de Saint-Julien de Tours',
    NS + 'marmoutier_blésois': '<b>Touraine</b>: Marmoutier Cartulaire blésois',
    NS + 'marmoutier_dunois': '<b>Touraine</b>: Marmoutier - Dunois',
    NS + 'marmoutier_fougères': '<b>Touraine</b>: Marmoutier - Fougères',
    NS + 'marmoutier_manceau': '<b>Touraine</b>: Marmoutier - Manceau',
    NS + 'marmoutier_pour_le_perche': '<b>Touraine</b>: Marmoutier - Pour le perche',
    NS + 'marmoutier_serfs': '<b>Touraine</b>: Marmoutier - Serfs',
    NS + 'marmoutier_leveque': '<b>Touraine</b>: Marmoutier - Trois actes faux ou interpolés',
    NS + 'marmoutier_vendomois': '<b>Touraine</b>: Marmoutier - Vendômois',
    NS + 'marmoutier_vendomois_appendix': '<b>Touraine</b>: Marmoutier - Vendômois, Appendix',
    NS + 'telma_marmoutier': '<b>Touraine</b>: Marmoutier (TELMA)',
    NS + 'pancarte_noire': '<b>Touraine</b>: Pancarte Noire',
    NS + 'tours_st_julien_denis': '<b>Touraine</b>: Saint-Julien de Tours',
    NS + 'telma_martin_tours': '<b>Touraine</b>: Saint-Martin de Tours (TELMA)',
    NS + 'marmoutier_laurain': '<b>Touraine</b>: Un acte faux de Marmoutier',
    NS + 'tours_gasnault': '<b>Touraine</b>: Une nouvelle charte de Théotolon',
    NS + 'tours': '<b>Touraine</b>: Formeln von Tours',
    NS + 'tours_ueberarbeitung': '<b>Touraine</b>: Tours-Überarbeitung',
    NS + 'werden': '<b>Werden</b>: Werden',
    NS + 'weissenburg': '<b>Wissembourg</b>: Weißenburg',
    NS + 'zuerich': '<b>Zürich</b>: Zürich',
}

# The buckets are keyed by label, so two collections with the same label would silently merge.
assert len(set(COLLECTION_LABELS.values())) == len(COLLECTION_LABELS), \
    "Duplicate label in COLLECTION_LABELS"

range_agg = {'date_range': {'field': 'min_date', 'format': 'yyyy',
                            'ranges': [{'key': '<499', 'from': '0002', 'to': '0499'},
                                       {'key': '500-599', 'from': '0500', 'to': '0599'},
                                       {'key': '600-699', 'from': '0600', 'to': '0699'},
                                       {'key': '700-799', 'from': '0700', 'to': '0799'},
                                       {'key': '800-899', 'from': '0800', 'to': '0899'},
                                       {'key': '900-999', 'from': '0900', 'to': '0999'},
                                       {'key': '>1000', 'from': '1000'}]}}

corpus_agg = {'filters': {'filters': {label: {'match': {'collection': collection}}
                                      for collection, label in COLLECTION_LABELS.items()}}}

no_date_agg = {'missing': {'field': 'min_date'}}
forgery_agg = {'filter': {'term': {'forgery': True}}}

AGGREGATIONS = {'range': range_agg,
                'corpus': corpus_agg,
                'no_date': no_date_agg,
                'forgeries': forgery_agg,
                'all_docs': {'global': {},
                             'aggs': {
                                 'range': range_agg,
                                 'corpus': corpus_agg,
                                 'no_date': no_date_agg,
                                 'forgeries': forgery_agg
                             }}}