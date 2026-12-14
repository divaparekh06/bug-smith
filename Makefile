setup:
	pip install -r requirements.txt -e .
setup-gpu: setup
	pip install -r requirements-gpu.txt
test:
	pytest -q
smoke:
	python scripts/build_dataset.py --sample
data:
	python scripts/build_dataset.py
train:
	python scripts/train.py
baseline:
	python scripts/evaluate.py --method rules --split val
eval:
	python scripts/evaluate.py --method model --split val
demo:
	python app/demo.py
