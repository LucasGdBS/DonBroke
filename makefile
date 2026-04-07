setup:
	#!/bin/bash
	uv sync
	uv pip install -e .

test:
	#!/bin/bash
	pytest