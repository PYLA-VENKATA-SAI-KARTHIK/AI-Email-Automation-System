# 🚀 Complete Setup Guide - AI Email Automation System

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation Steps](#installation-steps)
3. [Getting Your Gemini API Key](#getting-your-gemini-api-key)
4. [Configuration](#configuration)
5. [Running the System](#running-the-system)
6. [Troubleshooting](#troubleshooting)
7. [Next Steps](#next-steps)

---

## Prerequisites

Before you start, make sure you have:

- **Python 3.9 or higher** installed
  - Check: `python --version` or `python3 --version`
  - Download from: https://www.python.org/downloads/

- **pip** (Python package manager)
  - Usually comes with Python
  - Check: `pip --version` or `pip3 --version`

- **Git** (optional, for cloning)
  - Check: `git --version`
  - Download from: https://git-scm.com/downloads

- **Text editor or IDE**
  - VS Code (recommended): https://code.visualstudio.com/
  - PyCharm, Sublime Text, or any editor you prefer

- **Internet connection** (for API calls)

---

## Installation Steps

### Step 1: Navigate to Project Directory

```bash
cd path/to/Email
```

### Step 2: Create Virtual Environment (Recommended)

**Why?** Keeps project dependencies isolated from your system Python.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `google-generativeai` - Gemini API client
- `pydantic` - Data validation
- `python-dotenv` - Environment variable management
- `rich` - Beautiful terminal output

**Verify installation:**
```bash
pip list
```

You should see all the packages listed.

---

## Getting Your Gemini API Key

### Step 1: Go to Google AI Studio

Visit: https://makersuite.google.com/app/apikey

### Step 2: Sign In

Use your Google account to sign in.

### Step 3: Create API Key

1. Click **"Create API Key"**
2. Select **"Create API key in new project"** (or use existing project)
3. Copy the generated API key

**IMPORTANT:** 
- Keep this key secret! Never commit it to Git
- The free tier includes 60 requests per minute
- Perfect for learning and development

### Step 4: Save Your API Key

Create a `.env` file in the project root:

```bash
# On Windows
copy .env.example .env

# On Mac/Linux
cp .env.example .env
```

Edit `.env` and add your API key:

```
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-pro
TEMPERATURE=0.3
MAX_TOKENS=1000
```

**Verify `.env` file:**
```bash
# On Windows
type .env

# On Mac/Linux
cat .env
```

---

## Configuration

### Understanding Configuration Options

Edit `.env` to customize behavior:

```bash
# Required
GEMINI_API_KEY=your_key_here

# Optional (defaults shown)
GEMINI_MODEL=gemini-pro          # Which model to use
TEMPERATURE=0.3                   # 0.0-1.0 (lower = more consistent)
MAX_TOKENS=1000                   # Maximum response length
LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR
```

**Temperature Guide:**
- `0.0-0.3`: Very consistent, good for classification/extraction
- `0.4-0.7`: Balanced, good for summarization
- `0.8-1.0`: Creative, good for content generation

---

## Running the System

### Quick Start - Process Sample Email

```bash
python main.py
```

This runs the built-in sample email through all 4 stages.

### Process Your Own Email

Create a text file with your email content:

```bash
python main.py --file my_email.txt
```

### Batch Processing

Process all sample emails at once:

```bash
python main.py --batch
```

### Save Results to JSON

```bash
python main.py --file email.txt --save
```

Creates a JSON file with complete results.

### Quiet Mode (for automation)

```bash
python main.py --file email.txt --quiet
```

Minimal output, suitable for scripts.

### Interactive Demo Mode

```bash
python main.py demo
```

Step-by-step walkthrough with explanations.

### Test Individual Modules

```bash
# Test classifier only
python src/classifier.py

# Test summarizer only
python src/summarizer.py

# Test entity extractor only
python src/entity_extractor.py

# Test router only
python src/router.py

# Test validator
python src/validator.py
```

---

## Troubleshooting

### Problem: "GEMINI_API_KEY not found"

**Solution:**
1. Make sure `.env` file exists in project root
2. Check that `GEMINI_API_KEY=your_key` is in the file
3. No spaces around the `=` sign
4. No quotes around the key

### Problem: "Import google.generativeai could not be resolved"

**Solution:**
```bash
pip install google-generativeai
```

If still not working:
```bash
pip uninstall google-generativeai
pip install google-generativeai==0.3.2
```

### Problem: "ModuleNotFoundError: No module named 'pydantic'"

**Solution:**
```bash
pip install -r requirements.txt
```

Make sure you're in the virtual environment (see `(venv)` in prompt).

### Problem: API Rate Limit Exceeded

**Solution:**
- Free tier: 60 requests/minute
- Wait a minute and try again
- For production, upgrade to paid tier

### Problem: "Validation failed" errors

**Solution:**
- This is normal! LLMs can be unpredictable
- The system retries automatically (up to 3 times)
- If it keeps failing, check your prompts in `config/prompts.py`

### Problem: Slow processing

**Reasons:**
- API latency (network speed)
- Model processing time
- Multiple retries due to validation failures

**Solutions:**
- Use faster internet connection
- Reduce `MAX_TOKENS` in `.env`
- Use `gemini-pro` (faster than larger models)

### Problem: Python version issues

**Solution:**
```bash
# Check Python version
python --version

# If < 3.9, install Python 3.9+
# Then create new virtual environment
python3.9 -m venv venv
```

---

## Next Steps

### 1. Understand the Code

Read through the modules in this order:
1. `src/validator.py` - Learn about schema validation
2. `src/classifier.py` - Understand classification
3. `src/summarizer.py` - See prompt chaining
4. `src/entity_extractor.py` - Learn entity extraction
5. `src/router.py` - Understand routing logic
6. `src/pipeline.py` - See how it all connects
7. `main.py` - Learn the CLI interface

### 2. Experiment with Prompts

Edit `config/prompts.py` to:
- Add new categories
- Change output format
- Improve accuracy
- Handle edge cases

### 3. Test with Real Emails

- Copy real emails to text files
- Process them through the system
- Analyze the results
- Refine prompts based on failures

### 4. Extend the System

Ideas for improvements:
- Add email fetching from Gmail API
- Store results in a database (SQLite/PostgreSQL)
- Build a web dashboard (Flask/FastAPI)
- Add more entity types
- Implement feedback loops
- Create unit tests

### 5. Prepare for Interviews

Study these files for talking points:
- Each module has "INTERVIEW TALKING POINTS" section
- Practice explaining the architecture
- Understand the 93% time reduction calculation
- Be ready to discuss improvements

### 6. Learn More

Resources:
- **Prompt Engineering**: https://www.promptingguide.ai/
- **Gemini API Docs**: https://ai.google.dev/docs
- **Pydantic Tutorial**: https://docs.pydantic.dev/
- **LangChain**: https://python.langchain.com/ (for advanced workflows)

---

## Common Commands Cheat Sheet

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run system
python main.py                    # Default sample
python main.py --file email.txt   # Specific file
python main.py --batch            # All samples
python main.py demo               # Interactive demo

# Test modules
python src/classifier.py
python src/summarizer.py
python src/entity_extractor.py
python src/router.py

# Deactivate virtual environment
deactivate
```

---

## Project Structure Reference

```
email-automation/
├── README.md              # Project overview
├── SETUP_GUIDE.md        # This file
├── LEARNING_GUIDE.md     # Concepts and learning path
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── .env                  # Your API key (DO NOT COMMIT!)
├── .gitignore            # Git ignore rules
├── main.py               # Main entry point
├── config/
│   ├── __init__.py
│   └── prompts.py        # All AI prompts
├── src/
│   ├── __init__.py
│   ├── validator.py      # Schema validation
│   ├── classifier.py     # Stage 1: Classification
│   ├── summarizer.py     # Stage 2: Summarization
│   ├── entity_extractor.py  # Stage 3: Entity extraction
│   ├── router.py         # Stage 4: Routing
│   └── pipeline.py       # Pipeline orchestrator
└── sample_data/
    ├── email_support.txt
    ├── email_sales.txt
    ├── email_hr.txt
    └── email_billing.txt
```

---

## Getting Help

If you're stuck:

1. **Check error messages carefully** - They usually tell you what's wrong
2. **Read the code comments** - Every file has detailed explanations
3. **Test individual modules** - Isolate the problem
4. **Check your .env file** - Most issues are configuration
5. **Verify API key** - Make sure it's valid and has quota

---

## Success Checklist

Before considering setup complete:

- [ ] Python 3.9+ installed and working
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip list` shows packages)
- [ ] `.env` file created with valid API key
- [ ] `python main.py` runs successfully
- [ ] Sample emails process without errors
- [ ] Individual module tests pass
- [ ] You understand the basic architecture
- [ ] You can explain what each stage does

---

## Ready for Interviews?

Make sure you can:

- [ ] Explain the difference between AI Automations, Agents, and Agentic AI
- [ ] Describe all 4 stages of the pipeline
- [ ] Explain prompt chaining and why it's important
- [ ] Discuss JSON schema validation
- [ ] Calculate the 93% time reduction
- [ ] Suggest improvements to the system
- [ ] Explain how you'd scale it for production
- [ ] Discuss error handling and retry logic

---

**Congratulations!** 🎉 You now have a working AI automation system!

Next: Read `LEARNING_GUIDE.md` to deepen your understanding of the concepts.