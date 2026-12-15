"""Version-pinned public-source registry: exact URLs, not API credentials."""
US = 'https://www.frbsf.org/wp-content/uploads/'
BIS = 'https://data.bis.org/static/bulk/'
IMF = 'https://www.imf.org/external/datamapper/api/v2/'
WDI = 'https://api.worldbank.org/v2/en/indicator/'
URLS = {
    'pwt110.xlsx':'https://dataverse.nl/api/access/datafile/554105',
    'usmpd.xlsx':US+'USMPD.xlsx',
    'bs.xlsx':US+'monetary-policy-surprises-data.xlsx',
    'eampd.xlsx':'https://www.ecb.europa.eu/pub/pdf/annex/Dataset_EA-MPD.xlsx',
    'cbpol.zip':BIS+'WS_CBPOL_csv_flat.zip',
}
WEOCODES=['countries','NGDP_RPCH','PCPIPCH','GGXWDG_NGDP','GGXCNL_NGDP']
WDICODES=['TT.PRI.MRCH.XD.WD','NE.GDI.FTOT.KD.ZG','NE.CON.PRVT.KD.ZG','NE.GDI.FTOT.ZS','NY.GDP.MKTP.KD.ZG']
URLS.update({'imf_'+k+'.json':IMF+k for k in WEOCODES})
URLS.update({'wdi_'+k+'.zip':WDI+k+'?downloadformat=csv' for k in WDICODES})
