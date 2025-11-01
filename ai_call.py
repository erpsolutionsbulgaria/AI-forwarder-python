import os
import re
import json
import secrets
from dotenv import load_dotenv
from sqlalchemy import func
from openai import OpenAI
from helpers import add_position, sanity_check
from s3_utils import generate_presigned_get_url
from schemas import FileRequest, ShipmentItemFields
from database import SessionLocal
from models import CustomsCatalog

load_dotenv()
# Ensure your API key is set as an environment variable:
# export OPENAI_API_KEY="your_api_key_here"
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# helper to load prompt text
def load_prompt(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()
    
# Dependency that provides a session to each request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def construct_positions(req: FileRequest) -> str:
    """
    Sends a simple API call to OpenAI and returns the response text.

    Args:
        prompt (str): The text prompt to send to the model.

    Returns:
        str: The model's response text.
    """
    try:
        db = SessionLocal()

        response = await call_openai_api(req, "file_analysis_prompt.txt")

        print("RESPONSE: ", response)

        # if(response)
        positions = []
        data = json.loads(response)
        # if(data["invoice"]['items'].length != data["packing_list"]['items'].length)
           # something went wrong
        
        print("RANGE: ", range(len(data["invoice"]['items'])))

        for i in range(len(data["invoice"]['items'])):
            print("INDEX: ", i)
            data["packing_list"]['items'][i]['NET_WEIGHT'] = float(re.sub(r"[^0-9.\-]", "", str(data["packing_list"]['items'][i]['NET_WEIGHT'])))
            data["packing_list"]['items'][i]['GROSS_WEIGHT'] = float(re.sub(r"[^0-9.\-]", "", str(data["packing_list"]['items'][i]['GROSS_WEIGHT'])))
            data["packing_list"]['items'][i]['BOXES'] = int(re.sub(r"[^0-9.\-]", "", str(data["packing_list"]['items'][i]['BOXES'])))
            data["invoice"]['items'][i]['VALUE'] = float(re.sub(r"[^0-9.\-]", "", str(data["invoice"]['items'][i]['VALUE'])))

            item_data = {**data["invoice"]['items'][i], **data["packing_list"]['items'][i]}
            print("ITEM DATA: ", item_data)
            item_metadata = {
                "NET_WEIGHT": data["packing_list"]['items'][i]['NET_WEIGHT'],
                "GROSS_WEIGHT": data["packing_list"]['items'][i]['GROSS_WEIGHT'],
                "BOXES": data["packing_list"]['items'][i]['BOXES'],
                "VALUE": data["invoice"]['items'][i]['VALUE']
            }
            
            print("ITEM META_DATA: ", item_metadata)
            res = None
            hs_code = item_data["HS_CODE"] if "HS_CODE" in item_data else None
            print("HS_CODE: ", hs_code)
            if hs_code: add_position(positions, hs_code, item_metadata)
            # We haven't found the hs code in the docs nor in the email,
            # then we check in the database
            else:
                for key, value in item_data.items():
                    print("\n AAAAA>>>> ", key, value)
                    res = db.query(CustomsCatalog).filter(
                        func.replace(func.replace(CustomsCatalog.Artikel_ASIN, ' ', ''), '\n', '') == re.sub(r"\s+", "", str(value))).first()
                    if res:
                        hs_code = str(res.Zolltarifnummer)
                        item_metadata["SKU"] = str(res.Artikel_ASIN)
                        print("\n BBBBB>>>> ", key, value, hs_code, str(value))
                        if(hs_code!=""):
                            add_position(positions, hs_code, item_metadata)
                        break
            # for loop end
        if not sanity_check(positions, data):
            raise ValueError("Sanity check failed: positions and extracted_doc totals mismatch")
        
        # else throw err
        print("POSITIONS: ", positions)
        return response

    except Exception as e:
        print(f"Error: {e}")
        return ""

async def call_openai_api(req: FileRequest, prompt_path: str) -> str:
    """
    Sends a simple API call to OpenAI and returns the response text.

    Args:
        prompt (str): The text prompt to send to the model.

    Returns:
        str: The model's response text.
    """

    # load your system/user prompt
    base_prompt = load_prompt("prompts/" + prompt_path)
    print(secrets.token_hex(32))
    print(base_prompt)

    presigned_urls = []
    for file in req.filenames:
        file_url= generate_presigned_get_url(file, expires_in=900)
        presigned_urls.append({
            "type": "input_file",
            "file_url": file_url,
        })

    print("URLS: ", presigned_urls)
    try:
        response = client.responses.create(
        model="gpt-5",
        input=[
        {
            "role": "user",
            "content": [
                    { 
                        "type": "input_text",
                        "text": base_prompt
                    },
                    *presigned_urls
                ]
            }
        ])
        
        return response.output_text

    except Exception as e:
        print(f"Error: {e}")
        return ""
    
# if __name__ == "__main__":
#     result = call_openai_api()
#     print("\nOpenAI response:\n", result)
