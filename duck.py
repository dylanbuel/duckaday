#!/usr/bin/env python

import json
import random
import argparse
import requests
import logging
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WebhookHandler(logging.Handler):
    def __init__(self, webhook_url):
        super().__init__()
        self.webhook_url = webhook_url

    def emit(self, record):
        log_entry = self.format(record)
        try:
            send_webhook_message(self.webhook_url, log_entry)
        except Exception:
            # prevents the logger from failing recursively if the webhook is down
            pass

def getArgs():
    args = argparse.ArgumentParser(prog="Duck Daily")
    args.add_argument("-a", "--apikeys")
    return args.parse_args()

def getApiKey(apifile):
    with open(apifile, "r") as file:
        return json.load(file)

def send_webhook_message(webhook_url, message):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            payload = {"content": message}
            r = requests.post(webhook_url, json=payload, timeout=10)
            r.raise_for_status()
            return
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                sleep_time = 2 ** attempt
                time.sleep(sleep_time)
            else:
                raise e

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
    try:
        logger.info(f"Attempting to post duck to Discord")
        send_webhook_message(discordwebhook, duckurl)
        logger.info("Successfully posted duck to Discord")
    except Exception as e:
        logger.error(f"Failed to post duck to Discord: {e}")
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
        log_webhook = keys["log_webhook"]

        if log_webhook:
            webhook_handler = WebhookHandler(log_webhook)
            webhook_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            logger.addHandler(webhook_handler)
            logger.info("Logging initialized and streaming to webhook")

        duckgifs = findduck(gifhyApiKey)
        duckGifUrls = []
        for duck in duckgifs["data"]:
            duckGifUrls.append(duck["embed_url"])
        duckstring =  turnArrayIntoString(duckGifUrls)

        logger.info(f"Found duck GIF: {duckstring.strip()}")

        postduck(duckstring, discord)
    except Exception as e:
        logger.exception(f"Duck Daily failed: {e}")
