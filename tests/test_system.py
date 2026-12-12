import asyncio
import json
from pathlib import Path

from Gemini_Explainer import gemini_explainer


def test_system(tmp_path):

    input_folder = Path(__file__).parent
    output_folder = tmp_path

    demo_file = input_folder / ("Python Web Lecture.pptx")

    assert demo_file.exists()

    asyncio.run(gemini_explainer(input_folder, output_folder))

    output_file = output_folder / "Python Web Lecture.json"

    assert output_file.exists()
    assert output_file.is_file()

    with open(output_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, list)
    assert len(data) > 0