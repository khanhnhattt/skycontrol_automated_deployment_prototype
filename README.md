## Overview

Input: Pre-defined JSON structure in `/src/json/deployment.json`

Done:

* Validate input, then parse to `/src/json/terraform_spec.json`
* Based on generated `/src/json/terraform_spec.json`, generate `OUTPUT_DIR` based on `deployment_id`

Not done yet:

* Call API Cost Control
* Set up Terraform (connected CSPs, general config,...)
* Run deployment workflow

## Setup

1. **Create and activate virtual environment (recommended)**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

## Run the prototype

From the project root, run:

```bash
python -m src.main
```