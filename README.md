# Setup Instructions

## 1. Install the required libraries

Install all required Python packages using:

```bash
pip install -r requirements.txt
```

## 2. Create a `.env` file

Create a file named `.env` in the project root directory.

Add the following line:

```env
GROQ_API_KEY="your_api_key_here"
```

Replace `"your_api_key_here"` with your actual Groq API key.

## 3. Run the project

```bash
python agent.py
```