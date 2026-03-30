#!/bin/bash
# Run baseline uncertainty estimation on adversarial testbed data.
# Usage: bash scripts/run_adversarial.sh

python run/baseline_uncertainty.py \
    --data_path=data/ \
    --model_name_hf=meta-llama/Llama-2-7b-chat-hf \
    --task_type=adversarial_ver \
    --hf_use_auth_token PERSONAL_TOKEN
