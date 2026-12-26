# Image of the chat page for Google Cloud Run (EN-13, CHUNKY-141). Build and deploy steps: README.md, "Cloud deployment".
# The embedding model (bge-m3) and the index are built into the image, so a rebuild is needed after any change.
FROM python:3.12-slim
WORKDIR /app
# TZ: Turkey time (UTC+3) for the timestamps of the interaction log
ENV HF_HOME=/app/hf PYTHONUNBUFFERED=1 TZ=TRT-3
COPY . .
# Only the packages the chat page needs, CPU build of PyTorch. Keep the versions equal to requirements.txt.
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir numpy==2.5.4 transformers==5.23.0 huggingface-hub==2.4.0 google-auth==2.62.2 pyyaml==6.0.3 -r src/ui/requirements.txt
# Editable install: the code finds config/, prompts/ and index/ relative to the repository root
RUN pip install --no-cache-dir -e . --no-deps && python -m chunky.index
# The model is already in the image; do not contact Hugging Face at run time
ENV HF_HUB_OFFLINE=1
# Streamlit reads .streamlit/config.toml only when started from this folder
WORKDIR /app/src/ui
CMD exec python -m streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
