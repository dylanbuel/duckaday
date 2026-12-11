#!/usr/bin/env python

import json
import random
import argparse
import requests
import logging
import time
from discord import SyncWebhook

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def getArgs():
    args = argparse.ArgumentParser(prog="Duck Daily")
    args.add_argument("-a", "--apikeys")
    return args.parse_args()

def getApiKey(apifile):
    with open(apifile, "r") as file:
        return json.load(file)

def findduck(gifhyApiKey):
    url = f"https://api.giphy.com/v1/gifs/search?api_key={gifhyApiKey}&q=duck&limit=1&offset={random.randint(0, 256)}&rating=g&lang=en&bundle=messaging_non_clips"
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to fetch duck GIF (Attempt {attempt + 1}/{max_retries})")
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            return r.json()
        except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
            logger.warning(f"Error fetching duck GIF: {e}")
            if attempt < max_retries - 1:
                sleep_time = 2 ** attempt
                logger.info(f"Retrying in {sleep_time} seconds...")
                time.sleep(sleep_time)
            else:
                logger.error("Max retries reached for Giphy API")
                raise

def postduck(duckurl, discordwebhook):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to post duck to Discord (Attempt {attempt + 1}/{max_retries})")
            webhook = SyncWebhook.from_url(discordwebhook)
            webhook.send(duckurl)
            logger.info("Successfully posted duck to Discord")
            return
        except Exception as e:
            logger.warning(f"Error posting to Discord: {e}")
            if attempt < max_retries - 1:
                sleep_time = 2 ** attempt
                logger.info(f"Retrying in {sleep_time} seconds...")
                time.sleep(sleep_time)
            else:
                logger.error("Max retries reached for Discord Webhook")
                raise

def turnArrayIntoString(array):
    returnstring = ""
    for item in array:
        returnstring = item + "\n" + returnstring
    return returnstring

if __name__ == '__main__':
    args = getArgs()
    try:
        keys = getApiKey(args.apikeys)
        gifhyApiKey = keys["gifhy"]
        discord = keys["discord"]

        duckgifs = findduck(gifhyApiKey)
        duckGifUrls = []
        for duck in duckgifs["data"]:
            duckGifUrls.append(duck["embed_url"])
        duckstring =  turnArrayIntoString(duckGifUrls)

        logger.info(f"Found duck GIF: {duckstring.strip()}")

        postduck(duckstring, discord)
    except Exception as e:
        logger.exception(f"Duck Daily failed: {e}")
