import asyncio
import os
import pptx
from google.genai.errors import ClientError, APIError
from pptx import presentation
from dotenv import load_dotenv
from google import genai
import time

pptx_path = r"D:\The Gemini-Explainer\power-point_files"

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("GEMINI_API_KEY environment variable not found.")

client =genai.Client(api_key=api_key)


def clean_text(text: str) -> str:
    return " ".join(text.split())

def prompt_engine(content: str) -> str:
    prompt = f"""Explain the following slide content to a beginner software developer.
                Use simple language and provide a practical example. 
                 {content}"""

    return prompt

async def gemini_explainer():
    for file in os.listdir(pptx_path):
        if file.endswith(".pptx"):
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
                gemini_explanations = await asyncio.gather(*tasks, return_exceptions=True)

                for item in gemini_explanations:
                    if isinstance(item, Exception):
                        continue

                    print(item)

            except Exception as error:
                    print(error)



async def ask_gemini(prompt_text: str) -> str:
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            response = await client.aio.models.generate_content(model="gemini-3.5-flash-lite",
                                                                contents=prompt_text)
            return response.text or ""


        except APIError as error:
            if attempt == max_attempts - 1:
                raise
            if error.code == 503:
                await asyncio.sleep(3)
            else:
                raise

    raise RuntimeError("All attempts failed")


async def main():
    start_time = time.perf_counter()

    await gemini_explainer()
    print(f"Finished in {time.perf_counter() - start_time:.2f} seconds!")

if __name__ == "__main__":
    asyncio.run(main())