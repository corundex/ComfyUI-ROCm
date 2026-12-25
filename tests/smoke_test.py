#!/usr/bin/env python3
"""Generate real images and video through the ComfyUI API. Needs no packages.

Usage: smoke_test.py [--url http://localhost:8188] [sd15] [img2img] [z-image] [video]
Models: MODEL_DOWNLOAD=default for sd15 and img2img, z-image and video for the others.
On 16 GB cards, video needs COMFYUI_ARGS=--disable-smart-memory.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

PROMPT = "a red fox sitting on a mossy rock in a misty forest, morning light, detailed photo"


def node(class_type, **inputs):
    return {"class_type": class_type, "inputs": inputs}


def sampler(model, positive, negative, latent, **kw):
    return node("KSampler", model=model, positive=positive, negative=negative, latent_image=latent,
                **{"seed": int(time.time()), "denoise": 1.0, **kw})


def sd15():
    return {
        "1": node("CheckpointLoaderSimple", ckpt_name="v1-5-pruned-emaonly.safetensors"),
        "2": node("CLIPTextEncode", text=PROMPT, clip=["1", 1]),
        "3": node("CLIPTextEncode", text="blurry, low quality", clip=["1", 1]),
        "4": node("EmptyLatentImage", width=512, height=512, batch_size=1),
        "5": sampler(["1", 0], ["2", 0], ["3", 0], ["4", 0],
                     steps=20, cfg=7.0, sampler_name="euler", scheduler="normal"),
        "6": node("VAEDecode", samples=["5", 0], vae=["1", 2]),
        "7": node("SaveImage", images=["6", 0], filename_prefix="smoke/sd15"),
    }


def img2img():
    g = sd15()
    del g["7"]
    g["8"] = node("ImageScale", image=["6", 0], upscale_method="lanczos", width=768, height=768, crop="disabled")
    g["9"] = node("VAEEncode", pixels=["8", 0], vae=["1", 2])
    g["10"] = sampler(["1", 0], ["2", 0], ["3", 0], ["9", 0],
                      steps=20, cfg=7.0, sampler_name="euler", scheduler="normal", denoise=0.5)
    g["11"] = node("VAEDecode", samples=["10", 0], vae=["1", 2])
    g["12"] = node("SaveImage", images=["11", 0], filename_prefix="smoke/img2img")
    return g


def z_image():
    return {
        "1": node("UNETLoader", unet_name="z_image_turbo_bf16.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="lumina2", device="default"),
        "3": node("VAELoader", vae_name="ae.safetensors"),
        "4": node("ModelSamplingAuraFlow", model=["1", 0], shift=3.0),
        "5": node("CLIPTextEncode", clip=["2", 0],
                  text=PROMPT + ', next to a wooden sign with the text "ComfyUI on ROCm"'),
        "6": node("ConditioningZeroOut", conditioning=["5", 0]),
        "7": node("EmptySD3LatentImage", width=1024, height=1024, batch_size=1),
        "8": sampler(["4", 0], ["5", 0], ["6", 0], ["7", 0],
                     steps=8, cfg=1.0, sampler_name="res_multistep", scheduler="simple"),
        "9": node("VAEDecode", samples=["8", 0], vae=["3", 0]),
        "10": node("SaveImage", images=["9", 0], filename_prefix="smoke/z-image"),
    }


def video():
    return {
        "1": node("UNETLoader", unet_name="wan2.2_ti2v_5B_fp16.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"),
        "3": node("VAELoader", vae_name="wan2.2_vae.safetensors"),
        "4": node("ModelSamplingSD3", model=["1", 0], shift=8.0),
        "5": node("CLIPTextEncode", clip=["2", 0], text=PROMPT + ", the fox turns its head, slow camera move"),
        "6": node("CLIPTextEncode", clip=["2", 0], text="static, blurry, low quality, distorted"),
        "7": node("Wan22ImageToVideoLatent", vae=["3", 0], width=832, height=480, length=49, batch_size=1),
        "8": sampler(["4", 0], ["5", 0], ["6", 0], ["7", 0],
                     steps=20, cfg=5.0, sampler_name="uni_pc", scheduler="simple"),
        "9": node("VAEDecode", samples=["8", 0], vae=["3", 0]),
        "10": node("CreateVideo", images=["9", 0], fps=24.0),
        "11": node("SaveVideo", video=["10", 0], filename_prefix="smoke/video", format="auto", codec="auto"),
    }


TESTS = {"sd15": sd15, "img2img": img2img, "z-image": z_image, "video": video}


def call(url, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:2000]}") from None


def run(base, name, timeout):
    start = time.monotonic()
    prompt_id = call(f"{base}/api/prompt", {"prompt": TESTS[name]()})["prompt_id"]
    while time.monotonic() - start < timeout:
        entry = call(f"{base}/api/history/{prompt_id}").get(prompt_id)
        if entry:
            status = entry["status"]
            if status["status_str"] != "success":
                errors = [m[1] for m in status["messages"] if m[0] == "execution_error"]
                raise RuntimeError(json.dumps(errors)[:3000])
            files = [f for out in entry["outputs"].values() for v in out.values()
                     if isinstance(v, list) for f in v if isinstance(f, dict) and "filename" in f]
            if not files:
                raise RuntimeError("finished without output files")
            for f in files:
                with urllib.request.urlopen(f"{base}/api/view?{urllib.parse.urlencode(f)}", timeout=60) as r:
                    if len(r.read()) < 20000:
                        raise RuntimeError(f"{f['filename']} is suspiciously small, probably a blank picture")
            return time.monotonic() - start, [f["filename"] for f in files]
        time.sleep(0.5)
    raise RuntimeError(f"no result after {timeout} s")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="http://localhost:8188")
    p.add_argument("--timeout", type=int, default=900, help="seconds for each test")
    p.add_argument("tests", nargs="*", help=f"default: sd15. Known: {', '.join(TESTS)}")
    args = p.parse_args()
    names = args.tests or ["sd15"]
    if set(names) - set(TESTS):
        p.error(f"unknown test, use: {', '.join(TESTS)}")

    base = args.url.rstrip("/")
    device = call(f"{base}/api/system_stats")
    print("ComfyUI", device["system"]["comfyui_version"], "| torch", device["system"]["pytorch_version"],
          "|", device["devices"][0]["name"], flush=True)
    failed = False
    for name in names:
        try:
            seconds, files = run(base, name, args.timeout)
            print(f"PASS {name}: {seconds:.1f} s, {', '.join(files)}", flush=True)
        except (RuntimeError, OSError) as e:
            failed = True
            print(f"FAIL {name}: {e}", flush=True)
    sys.exit(failed)


if __name__ == "__main__":
    main()
