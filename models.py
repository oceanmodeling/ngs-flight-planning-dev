"""STOFS forecast models that the flight planning and QC scripts can use.

Kept free of heavy imports so the app (app.py) can read it too.
"""
import datetime

STOFS_BUCKET = 'noaa-gestofs-pds'
LMSL_PATH = 'noaa-nos-stofs2d-pds/_archive/msl_2017-2019_avg/GSTOFSv5.6.5_msl_2017-2019_avg_20241619.nc'

# Forecast models that can be used. Paths use {ymd} (e.g. 20261214) and
# {hh} (e.g. 06) for the forecast cycle.
#   lmsl        bucket/key of the mean sea level file subtracted from zeta
#   lmsl_match  'exact': the LMSL file is on the same mesh (node for node);
#               'nearest': it is on another mesh, so each forecast node
#               takes the value of the nearest LMSL node within
#               LMSL_NEAREST_MAX_DIST_M (see _get_lmsl_for_nodes).
STOFS_MODELS = {
    'operational': {
        'label': 'STOFS-2D-Global (operational, barotropic)',
        'short': 'Operational (barotropic)',
        'bucket': STOFS_BUCKET,
        'key': 'stofs_2d_glo.{ymd}/stofs_2d_glo.t{hh}z.fields.cwl.nc',
        'format': 'hdf5',
        'first_hour': 0,
        'lmsl': LMSL_PATH,
        'lmsl_match': 'exact',
    },
    'baroclinic': {
        'label': 'STOFS-2D-Global baroclinic (Notre Dame shadow run)',
        'short': 'Baroclinic (Notre Dame shadow run)',
        'bucket': 'noaa-nos-stofs2d-pds',
        'key': 'STOFS-2D-Glo-shadow-UND/stofs_2d_glo_und.{ymd}/t{hh}z/Forecast/fort.63.nc',
        'format': 'netcdf3',
        'first_hour': 1,      # the first forecast time is 1 hour after the cycle
        'lmsl': 'noaa-nos-stofs2d-pds/STOFS-2D-Glo-shadow-UND/mean_sea_level.nc',
        'lmsl_match': 'nearest',
    },
}
LMSL_NEAREST_MAX_DIST_M = 1000.0


def forecast_location(init_datetime: datetime.datetime,
                      model: str = 'operational') -> tuple[str, str]:
    """S3 bucket and key of the forecast file for a model and cycle."""
    if model not in STOFS_MODELS:
        raise ValueError(f"Unknown model {model!r}: use one of {', '.join(STOFS_MODELS)}.")
    m = STOFS_MODELS[model]
    return m['bucket'], m['key'].format(ymd=init_datetime.strftime('%Y%m%d'),
                                        hh=init_datetime.strftime('%H'))
