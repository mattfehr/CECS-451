import google.generativeai as genai
import trafilatura
import json
import argparse
import time
import sys
import requests
from bs4 import BeautifulSoup
import urllib.robotparser
from urllib.parse import urlparse
import os
from dotenv import load_dotenv

if __name__ == "__main__":
    
    #build and configure the gemini model client
    load_dotenv()
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    genai.configure(api_key = GEMINI_API_KEY, transport="rest")     
    config = {
        "temperature": 0.2,
        "top_p" : 0.9,
        "top_k" : 40,
        "max_output_tokens" : 512
    }
    model = genai.GenerativeModel("models/gemini-1.5-flash-latest", generation_config=config)

    #build the parser object in order to get the url from the command line
    parser = argparse.ArgumentParser(description="Summarize a webpage using Gemini.")
    parser.add_argument("--url", required=True)
    args = parser.parse_args()
    url = args.url

    #check robots.txt to see if we're allowed to scrape this URL
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"    #url for webdommains robots.txt

    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_url)

    try:
        rp.read()
        allowed = rp.can_fetch("*", url)        #use parsed robots.txt to determine if the specific url can be read
    except Exception as e:
        print(f"Cannot read robots.txt: {e}")
        allowed = True #assume permission if it cant be read

    if not allowed:
        sys.exit(f"Scraping not allowed by robots.txt: {url}")

    #try to fetch the html from the url and then try to extract the text
    extracted_data = None
    for attempt in range(3):
        try:
            downloaded_url = trafilatura.fetch_url(url)

            if downloaded_url:
                extracted_data = trafilatura.extract(downloaded_url)

            if not downloaded_url or not extracted_data:
                print("Fall back to BeautifulSoup.")

                response = requests.get(url, timeout=10)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, 'html.parser')
                paragraphs = soup.find_all('p')
                extracted_data = ' '.join(p.get_text() for p in paragraphs)

                if not extracted_data.strip():
                    raise ValueError("Both extractions failed")

            break

        except Exception as e:
            print(f"Error: {e}")
            if attempt < 2:
                time.sleep(2)
            else:
                sys.exit("Failed to extract content after 3 attempts.")

    #build the prompt for the model - we want it to only spit out valid json with nothing more
    for attempt in range(3):
        try:
            prompt = (
                f"You are a JSON API for summarizing. Do not explain or add formatting.\n"
                f"Here is the text extracted from this URL:\n\n{extracted_data}\n\n"
                "Return only valid JSON with the following structure and nothing else:\n\n"
                "{\n"
                '  "summary": "<3-sentence summary of the article>",\n'
                '  "keywords":  ["<exactly 5 keywords or short phrases>"],\n'
                f'  "reference": "{url}"\n'
                "}\n"
                "Do not include markdown or code block formatting (no ``` or ```json).\n"
                "The output language in the summary should be the same as the input language"
            )

            #feed the prompt into the model, get its response, parse the response and print the results
            try:
                response = model.generate_content(prompt)
                result = json.loads(response.text)

                #print out in required format
                print(f"From URL: {url}")
                print(f"Summary:\n{result['summary']}")
                print(f"Keywords: {', '.join(result['keywords'])}")
                print(f"References: {result['reference']}")

                #write to json file
                with open('output.json', 'w') as json_file:
                    json.dump(result, json_file, indent=4)

                break

            except json.JSONDecodeError:
                print("Gemini did not return valid JSON. Raw output:")
                print(response.text)

        except Exception as e:
            print(f"Error during gemini prompt: {e}")
            if attempt < 2:
                time.sleep(2)
            else:
                sys.exit("Gemini API failed after 3 attempts.")
