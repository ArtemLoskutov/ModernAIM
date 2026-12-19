import time
from contextlib import asynccontextmanager
import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from transformers import AutoTokenizer, AutoModelForCausalLM
from fastapi.responses import FileResponse

MODEL_DIR = "../model"

model = None
tokenizer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, local_files_only=True)
    tokenizer.pad_token = tokenizer.eos_token
    model.to("cpu")
    model.eval()
    yield
    model = None
    tokenizer = None

app = FastAPI(title="DistilGPT2 API", lifespan=lifespan)

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1)
    max_new_tokens: int = Field(default=100, ge=1, le=200)
    temperature: float = Field(default=0.8, gt=0, le=2)

class GenerateResponse(BaseModel):
    prompt: str
    generated_text: str
    inference_time_ms: float

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": model is not None
    }

@app.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    if model is None: raise HTTPException(status_code=503, detail="Model not loaded")
    inputs = tokenizer(request.prompt, return_tensors="pt")
    start = time.perf_counter()
    with torch.no_grad():
        outputs = model.generate(
            inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_new_tokens=request.max_new_tokens,
            temperature=request.temperature,
            do_sample=True,
            pad_token_id=tokenizer.pad_token_id
        )

    elapsed = (time.perf_counter() - start) * 1000
    new_tokens = outputs[0][inputs["input_ids"].shape[1]:]
    text = tokenizer.decode(new_tokens, skip_special_tokens=True)
    return GenerateResponse(
        prompt=request.prompt,
        generated_text=text,
        inference_time_ms=round(elapsed, 2)
    )
