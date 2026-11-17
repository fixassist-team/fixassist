set -a && source .env && set +a
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
