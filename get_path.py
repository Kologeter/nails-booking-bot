import os
from pathlib import Path
from loader import logger


async def get_path_prices(file, mode):
    if mode == 'portfolio':
        path_to_files = Path(__file__).parent / 'media' / 'portfolio' / file
    else:
        path_to_files = Path(__file__).parent / 'media' / 'price' / file
    logger.debug(f'path_to_files: {path_to_files}')
    return path_to_files

async def get_path_without_price(mode):
    png_files = []
    if mode == 'portfolio':
        path_to_files = Path(__file__).parent / 'media' / 'portfolio'
    elif mode == 'media':
        path_to_files = Path(__file__).parent / 'media' / 'price'
    logger.debug(f'path_to_files: {path_to_files}')
    return path_to_files


async def get_png_files(mode):
    png_files = []
    if mode == 'portfolio':
        path_to_files = Path(__file__).parent / 'media' / 'portfolio'
    else:
        path_to_files = Path(__file__).parent / 'media' / 'price'
    logger.debug(f'path_to_files: {path_to_files}')
    for file_name in os.listdir(path_to_files):
        if file_name.endswith('.png'):
            png_files.append(file_name)
    return png_files

async def get_path_to_ics_files():
    path_to_files = Path(__file__).parent / 'ico_files'
    return path_to_files

