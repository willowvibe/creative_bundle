"""AI-restyled thumbnail backgrounds from the owner's own photos (PoYo nano-banana-2.1 edit, $0.02 each).

Usage (from video-editor, so its .env and packages load):
  cd video-editor && set -a && . ./.env && set +a && \
    .venv/bin/python ../video-projects/videos/2026-12-04/nuts-laddu/thumb/make_bg.py a b
Writes thumb/bg-ai-<v>.png. Requests are saved in thumb/<v>-ai.json.
"""
import asyncio
import json
import sys
from pathlib import Path

from video_editor_asset_ingestion.config import ProviderConfig
from video_editor_asset_ingestion.models import AssetRequest, AssetType
from video_editor_asset_ingestion.providers.visual.poyo_ai import PoyoAIProvider

HERE = Path(__file__).resolve().parent
RAW = Path("/home/harish/Videos/nuts and dry fruits laddu")
TAIL = ("Place the subject on the LEFT 55% of a 16:9 frame; the RIGHT 45% is a plain, dark warm-charcoal "
        "background with soft shadow and nothing on it, for text later. Photorealistic, appetising, crisp at small "
        "size. No people, no hands, no text, no letters, no numbers, no logos, no watermark.")
JOBS = {
    "a": {
        "ref": RAW / "PXL_20260609_121240403.jpg",
        "prompt": "Keep these exact laddus from the reference photo (same shape, texture, visible nuts, seeds and "
                  "coconut). Restyle as a premium food-photography hero shot: four or five laddus stacked on a dark "
                  "rustic wooden board, a few loose almonds, cashews, pumpkin seeds and a small piece of jaggery "
                  "scattered beside them, warm golden side light, shallow depth of field, rich warm colours. " + TAIL,
    },
    "b": {
        "ref": RAW / "PXL_20260609_112739629.jpg",
        "prompt": "Keep this exact steel plate of roasted ingredients from the reference photo (peanuts, pumpkin "
                  "seeds, cashews, makhana, sunflower seeds, poha, chia seeds) and add three finished dry-fruit "
                  "laddus in front of the plate. Restyle as a premium overhead food-photography shot on a dark slate "
                  "surface, warm golden light, gentle shadows, rich warm colours. " + TAIL,
    },
}


async def one(v: str) -> None:
    job = JOBS[v]
    params = {"model": "nano-banana-2.1", "reference_images": [str(job["ref"])],
              "model_kwargs": {"size": "16:9", "resolution": "2K"}}
    (HERE / f"{v}-ai.json").write_text(json.dumps({"prompt": job["prompt"], **params}, indent=1, default=str))
    req = AssetRequest(asset_id=f"thumb-{v}", job_id="nuts-laddu", scene_id="thumb", asset_type=AssetType.IMAGE,
                       prompt=job["prompt"], provider="poyo_ai", params=params, output_ext="png")
    async with PoyoAIProvider(ProviderConfig(api_key_env="POYO_API_KEY")) as p:
        res = await p.generate(req, HERE / f"bg-ai-{v}.png")
    print(v, res)


async def main() -> None:
    await asyncio.gather(*(one(v) for v in sys.argv[1:]))


if __name__ == "__main__":
    asyncio.run(main())
