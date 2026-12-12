import asyncio
import os
import random
import pptx
from google.genai.errors import APIError
from pptx import presentation
from dotenv import load_dotenv
from google import genai
import time
import json
import argparse

# CLI feature ==================================
parser = argparse.ArgumentParser(
    description="Generate slide explanations using Gemini"
)

parser.add_argument(
    "--input",
    type=str,
    default="power-point_files",
    help="Folder containing PowerPoint files"
)

parser.add_argument(
    "--output",
    type=str,
    default="results",
    help="Folder for generated JSON files"
)
#===============================================


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

pptx_path = os.path.join(BASE_DIR, "power-point_files")
save_path = os.path.join(BASE_DIR, "results")

# setting up Gemini_API_KEY ================================
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("GEMINI_API_KEY environment variable not found.")

client =genai.Client(api_key=api_key)

#=========================================================


def clean_text(text: str) -> str:
    """
    Remove extra whitespace and normalize text to a single line.
    """
    return " ".join(text.split())

def prompt_engine(content: str) -> str:
    """Generate an AI prompt for explaining PowerPoint slide content"""

    prompt = f"""Explain the following slide content to a beginner software developer.
                Use simple language and provide a practical example. 
                 {content}"""

    return prompt


def save_json(save_path: str, json_data: list, file_name) -> None:

    """Save data to a JSON file using the original file name"""

    new_filename = os.path.splitext(file_name)[0] + ".json"

    file_path = os.path.join(save_path, new_filename)

    with open(file_path, "w", encoding= "UTF-8") as file:
        json.dump(json_data, file, indent=4)

async def gemini_explainer(pptx_path, save_path):

    """Asynchronously generate explanations for PowerPoint slides.

    Extract text from PowerPoint files, generate prompts,
    send concurrent requests to the Gemini API, and save
    the generated explanations as JSON files.

    """

    os.makedirs(save_path, exist_ok=True)

    for file in os.listdir(pptx_path):
        if file.endswith(".pptx"):
            print(f"The explanation of {file} \n\n")

            file_path = os.path.join(pptx_path, file)
            prs = pptx.Presentation(file_path)
            prompts = []
            tasks = []

            for slide in prs.slides:
                texts = []
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        content = clean_text(shape.text)
                        if content:
                            texts.append(content)
                if texts:
                    slide_content = "\n".join(texts)
                    prompt_text = prompt_engine(slide_content)
                    prompts.append(prompt_text)

            for prompt in prompts:
                task = asyncio.create_task(ask_gemini(prompt))
                tasks.append(task)

                await asyncio.sleep(2)

            try:
                gemini_explanations = list(await asyncio.gather(*tasks, return_exceptions=True))

                for i, item in enumerate(gemini_explanations):
                    if isinstance(item, Exception):
                        gemini_explanations[i] = str(item)


                save_json(save_path, gemini_explanations, file)

            except Exception as error:
                    print(error)



async def ask_gemini(prompt_text: str) -> str:

    """Asynchronously send a prompt to the Gemini API.

    Retry failed requests up to five attempts using exponential
    backoff with random jitter for temporary API errors (429 and 503).
    """

    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            response = await client.aio.models.generate_content(model="gemini-3.5-flash-lite",
                                                                contents=prompt_text)
            return response.text or ""


        except APIError as error:
            if attempt == max_attempts - 1:
                raise
            if error.code == 503 or error.code == 429:
                await asyncio.sleep(3 * 2 ** attempt + random.random())
            else:
                raise

    raise RuntimeError("All attempts failed")


async def main():
    """Run the Gemini PowerPoint Explainer application.

        Parse command-line arguments, execute the asynchronous
        PowerPoint explanation process, and display the total
        execution time.
    """

    parser = argparse.ArgumentParser(
        description="Gemini PowerPoint Explainer"
    )

    parser.add_argument("--input", default="power-point_files")
    parser.add_argument("--output", default="results")

    args = parser.parse_args()

    start_time = time.perf_counter()

    await gemini_explainer(pptx_path, save_path)
    print(f"Finished in {time.perf_counter() - start_time:.2f} seconds!")

if __name__ == "__main__":
    asyncio.run(main())