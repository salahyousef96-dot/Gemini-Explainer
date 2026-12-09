import os
import pptx
from pptx import presentation

pptx_path = r"D:\The Gemini-Explainer\power-point_files"

def clean_text(text: str) -> str:
    return " ".join(text.split())

#def prompt_engine(content: str) -> str:


def gemini_explainer():
    for file in os.listdir(pptx_path):
        if file.endswith(".pptx"):
            file_path = os.path.join(pptx_path, file)
            prs = pptx.Presentation(file_path)

            for slide in prs.slides:
                texts = []
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        content = clean_text(shape.text)
                        if content:
                            texts.append(content)
                            #prompt_text = prompt_engine(content)
                if texts:
                    slide_content = "\n".join(texts)
                    print(f"{slide_content}\n")



gemini_explainer()