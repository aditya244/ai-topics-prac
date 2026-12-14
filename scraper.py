from bs4 import BeautifulSoup
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
from IPython.display import Markdown, display, update_display

load_dotenv()

# Standard Headers
headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

def fetch_website_links(url):
    response = requests.get(url, headers=headers)
    print("response + ", response)
    soup = BeautifulSoup(response.content, "html.parser")
    links = []

    for a in soup.find_all("a"):
        link = a.get("href")

        if link:
            links.append(link)

    # print(json.dumps(links, indent=2))
    return links


#fetch_website_links("https://edwarddonner.com")

link_system_prompt = """
You are provided with a list of links found on a webpage.
You are able to decide which of the links would be most relevant to include in a brochure about the company,
such as links to an About page, or a Company page, or Careers/Jobs pages.
You should respond in JSON as in this example:

{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""

def get_relevant_links_from_list(url):
    user_prompt = f"""
        Here is the list of links on the website {url} -
        Please decide which of these are relevant web links for a brochure about the company, 
        respond with the full https URL in JSON format.
        Do not include Terms of Service, Privacy, email links.

        Links (some might be relative links):
        """

    links = fetch_website_links(url)
    user_prompt += "\n".join(links)
    print(user_prompt)
    return user_prompt


# get_relevant_links_from_list("https://edwarddonner.com")


def select_relevant_links(url):
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-5-nano",
        reasoning_effort="low",
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": get_relevant_links_from_list(url)}
        ],
        response_format={"type":"json_object"}
    )
    result = response.choices[0].message.content
    links = json.loads(result)
    print("Relevant links \n", links)
    print(f"Found {len(links['links'])} relevant links.")
    return links

# select_relevant_links("https://edwarddonner.com")

def fetch_website_content(url):
    """
    Return the title and contents of the website at the given url;
    truncate to 2,000 characters as a sensible limit
    """
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.string if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(['script', "style", "img", "input"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return(title + "\n\n" + text[:2000])


# fetch_websitv r ge_content("https://edwarddonner.com")

def fetch_page_and_all_relevant_link_contents(url):
    # first fetch content of the home page
    # then get the relevant links of the page
    # then fetch content of each relevant links page
    # join all of them and then send to AI
    landing_page_content = fetch_website_content(url)
    relevant_links = select_relevant_links(url)
    result = f"## Landing page content: \n\n {landing_page_content} \n ## Relevant Links: \n "
    for link in relevant_links['links']:
        #print('link',link)
        result += f"\n\n## Link:{link['type']} \n"
        print('Result', result)
        result += fetch_website_content(link['url'])
        print('Final result', result)
        return result

    
#fetch_page_and_all_relevant_link_contents("https://edwarddonner.com")

brochure_system_prompt = """
You are an assistant that analyzes the contents of several relevant pages from a company website
and creates a short brochure about the company for prospective customers, investors and recruits.
Respond in markdown without code blocks.
Include details of company culture, customers and careers/jobs if you have the information.
"""


def get_brochure_user_prompt(company_name, url):
    user_prompt = f"""
You are looking at a company called: {company_name}
Here are the contents of its landing page and other relevant pages;
use this information to build a short brochure of the company in markdown without code blocks.\n\n
"""
    user_prompt += fetch_page_and_all_relevant_link_contents(url)
    user_prompt = user_prompt[:5_000] # _ is used for identifiers to read large numbers easily, like 5,000
    return user_prompt

def create_brochure(company_name, url):
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-5-nano",
        reasoning_effort="minimal",
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content":get_brochure_user_prompt(company_name, url)}
        ]
    )
    result = response.choices[0].message.content
    display(Markdown(result))
    print(result)


create_brochure("HuggingFace", "https://huggingface.co")