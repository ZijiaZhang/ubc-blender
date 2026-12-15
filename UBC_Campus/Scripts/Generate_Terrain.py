"""Extract Canadian HRDEM Mosaic LiDAR ground and surface grids for Point Grey.

Run with the workspace GIS Python. Outputs in References/Terrain are generated
data. No Blender files or manually authored assets are touched. See Terrain.md.
"""
import argparse
import hashlib
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import certifi
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject, transform_bounds, Resampling
from rasterio.windows import Window
import requests

ROOT = Path(__file__).resolve().parents[1] / 'References' / 'Terrain'
STAC = 'https://datacube.services.geo.ca/stac/api/search?bbox=-123.284,49.222,-123.20,49.29&collections=hrdem-mosaic-1m&limit=100'
TILE = '2_3-mosaic-1m'
WEST, SOUTH, EAST, NORTH = BOUNDS = 479360, 5452288, 485632, 5459456
PITCH = 2
DEST = 'EPSG:32610'
TEMP_NODATA = -32767.0
LICENCE = 'Contains information licensed under the Open Government Licence – Canada. https://open.canada.ca/en/open-government-licence-canada/'


def fetch_metadata(refresh=False):
    meta = ROOT / (TILE + '.json')
    if refresh or not meta.exists():
        res = requests.get(STAC, timeout=45)
        res.raise_for_status()
        record = next(f for f in res.json()['features'] if f['id'] == TILE)
        tmp = meta.with_suffix('.partial')
        tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
        tmp.replace(meta)
    return json.loads(meta.read_text(encoding='utf-8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def get_window(asset, url, refresh):
    """Fetch only the required full-resolution TIFF blocks, then cache offline."""
    path = ROOT / f'{TILE}-{asset}-crop.tif'
    if path.exists() and not refresh:
        return path
    if not refresh and path.with_name(path.name + '.sha256').exists():
        from Restore_Terrain import restore
        return restore(path)
    print('Reading 1 m ' + asset + ' blocks from ' + url, flush=True)
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CURL_CA_BUNDLE=certifi.where(),
                 GDAL_HTTP_TIMEOUT='90', GDAL_HTTP_MAX_RETRY='4',
                 GDAL_HTTP_RETRY_DELAY='2', GDAL_HTTP_MULTIRANGE='YES',
                 GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES'):
        with rio.open(url) as ds:
            if ds.crs.to_epsg() != 3979 or ds.res != (1., 1.) or ds.nodata != TEMP_NODATA:
                raise ValueError(f'Unexpected grid in {url}')
            bounds = transform_bounds(DEST, ds.crs, *BOUNDS, densify_pts=41)
            subset = ds.window(*bounds)
            # Four pixels beyond the target bounds for the resampling kernel.
            window = Window(int(subset.col_off) - 4, int(subset.row_off) - 4,
                            int(subset.width) + 10, int(subset.height) + 10)
            source = ds.read(1, window=window)
            profile = ds.profile.copy()
            profile.update(transform=ds.window_transform(window), width=window.width,
                           height=window.height, compress='deflate', predictor=3, zlevel=2)
    if np.count_nonzero(source != TEMP_NODATA) < source.size * .15:
        raise ValueError('Unexpectedly little coverage in source data')
    tmp = path.with_suffix('.partial')
    with rio.open(tmp, 'w', **profile) as file:
        file.write(source, 1)
        file.update_tags(provider='Natural Resources Canada', url=url, licence=LICENCE,
                         vertical_datum='CGVD2013', asset=asset)
    tmp.replace(path)
    print('Cached ' + path.name, flush=True)
    return path


def process(asset, meta, refresh):
    url = meta['assets'][asset]['href']
    path = get_window(asset, url, refresh)
    output = ROOT / ('dem.tif' if asset == 'dtm' else 'dsm.tif')
    tmp = output.with_suffix('.partial')
    transform = from_origin(WEST, NORTH, PITCH, PITCH)
    shape = ((NORTH - SOUTH) // PITCH, (EAST - WEST) // PITCH)
    data = np.empty(shape, dtype=np.float32)
    source_sha = digest(path)
    with rio.open(path) as ds:
        if ds.tags().get('url') != url or ds.crs.to_epsg() != 3979:
            raise ValueError('Cached source does not match STAC record or CRS')
        reproject(rio.band(ds, 1), data, src_nodata=TEMP_NODATA, dst_crs=DEST,
                  dst_transform=transform, dst_nodata=TEMP_NODATA,
                  resampling=Resampling.bilinear, num_threads=4, warp_mem_limit=512)
    valid = data != TEMP_NODATA
    # Check a campus sample near the Clock Tower, independently of coverage over water.
    row, col = rio.transform.rowcol(transform, 481812, 5457168)
    if not (np.isfinite(data).all() and .50 < valid.mean() <= 1 and
            50 < data[row, col] < 200 and data.min(where=valid, initial=0) > -30
            and data.max() < 300):
        raise ValueError(f'Unexpected heights or coverage in {asset}')
    with rio.open(tmp, 'w', driver='GTiff', height=shape[0], width=shape[1],
                  count=1, dtype='float32', crs=DEST, transform=transform,
                  nodata=TEMP_NODATA, tiled=True, blockxsize=512, blockysize=512,
                  compress='deflate', predictor=3) as ds:
        ds.write(data, 1)
        ds.set_band_description(1, 'Terrain' if asset == 'dtm' else 'Surface')
        ds.set_band_unit(1, 'm')
        ds.update_tags(provider='Natural Resources Canada', url=url, licence=LICENCE,
                       vertical_datum='CGVD2013', asset=asset,
                       native_crop_sha256=source_sha, resampling='bilinear')
    with rio.open(tmp) as ds:
        assert ds.crs.to_epsg() == 32610 and tuple(ds.bounds) == BOUNDS
        assert np.array_equal(ds.read(1), data)
    tmp.replace(output)
    report = dict(native_crop=path.name, native_crop_sha256=source_sha, source_url=url,
                  file=output.name, sha256=digest(output), valid_cells=int(valid.sum()),
                  nodata_cells=int((~valid).sum()), min_m=float(data[valid].min()),
                  max_m=float(data[valid].max()))
    print('Verified ' + output.name, report, flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Refetch STAC record and native crops')
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    metadata = fetch_metadata(args.refresh)
    with ThreadPoolExecutor(2) as pool:
        grids = list(pool.map(lambda asset: process(asset, metadata, args.refresh), ('dtm', 'dsm')))
    summary = dict(source='Natural Resources Canada HRDEM Mosaic', licence=LICENCE,
                   source_catalogue=STAC, tile=TILE, horizontal=DEST, vertical='CGVD2013',
                   bounds_wsen=BOUNDS, grid_pitch_m=PITCH, nodata=TEMP_NODATA,
                   interpolation='bilinear', rasters=grids)
    report = ROOT / 'terrain_info.json'
    tmp = report.with_suffix('.partial')
    tmp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(report)


if __name__ == '__main__':
    main()
