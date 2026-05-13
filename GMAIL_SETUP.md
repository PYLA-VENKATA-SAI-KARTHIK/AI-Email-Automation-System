# 📧 Gmail API Setup Guide

## 🎯 Overview

This guide will help you set up Gmail API integration so your system can automatically fetch and process emails from your Gmail account.

**Time needed:** 10-15 minutes  
**Cost:** FREE (no credit card required)

---

## 📋 Prerequisites

- Google account (Gmail)
- Internet connection
- Project already set up (you've completed the basic setup)

---

## 🚀 Step-by-Step Setup

### Step 1: Go to Google Cloud Console

1. Open your browser and go to: https://console.cloud.google.com/
2. Sign in with your Google account

---

### Step 2: Create a New Project

1. Click on the **project dropdown** at the top (next to "Google Cloud")
2. Click **"NEW PROJECT"**
3. Enter project details:
   - **Project name:** `Email Automation` (or any name you like)
   - **Location:** Leave as default
4. Click **"CREATE"**
5. Wait for the project to be created (takes ~30 seconds)
6. Make sure your new project is selected in the dropdown

---

### Step 3: Enable Gmail API

1. In the left sidebar, go to **"APIs & Services"** → **"Library"**
   - Or use this direct link: https://console.cloud.google.com/apis/library

2. In the search box, type: **"Gmail API"**

3. Click on **"Gmail API"** from the results

4. Click the blue **"ENABLE"** button

5. Wait for it to enable (~10 seconds)

---

### Step 4: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
   - Or use this link: https://console.cloud.google.com/apis/credentials

2. Click **"+ CREATE CREDENTIALS"** at the top

3. Select **"OAuth client ID"**

4. If you see "Configure consent screen" warning:
   - Click **"CONFIGURE CONSENT SCREEN"**
   - Select **"External"** (unless you have Google Workspace)
   - Click **"CREATE"**
   
5. Fill in OAuth consent screen:
   - **App name:** `Email Automation System`
   - **User support email:** Your email
   - **Developer contact:** Your email
   - Click **"SAVE AND CONTINUE"**
   
6. On "Scopes" page:
   - Click **"ADD OR REMOVE SCOPES"**
   - Search for: `gmail.readonly`
   - Check: `https://www.googleapis.com/auth/gmail.readonly`
   - Search for: `gmail.modify`
   - Check: `https://www.googleapis.com/auth/gmail.modify`
   - Click **"UPDATE"**
   - Click **"SAVE AND CONTINUE"**

7. On "Test users" page:
   - Click **"+ ADD USERS"**
   - Enter your Gmail address
   - Click **"ADD"**
   - Click **"SAVE AND CONTINUE"**

8. Review and click **"BACK TO DASHBOARD"**

9. Now go back to **"Credentials"** tab

10. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**

11. Configure OAuth client:
    - **Application type:** Desktop app
    - **Name:** `Email Automation Desktop`
    - Click **"CREATE"**

12. A popup will show your credentials:
    - Click **"DOWNLOAD JSON"**
    - Save the file

---

### Step 5: Add Credentials to Your Project

1. **Rename the downloaded file** to `credentials.json`

2. **Move it to your project directory:**
   ```
   C:\Users\satya sai\OneDrive\Desktop\Email\credentials.json
   ```

3. **Verify the file is in the right place:**
   ```bash
   # In your project directory, you should see:
   dir credentials.json
   ```

---

### Step 6: Install Gmail API Dependencies

```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Install Gmail API libraries
pip install --upgrade google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

---

### Step 7: Test Gmail Connection

```bash
# Run the Gmail fetcher test
python src/gmail_fetcher.py
```

**What will happen:**
1. A browser window will open
2. You'll be asked to sign in to Google
3. You'll see a warning "Google hasn't verified this app"
   - Click **"Advanced"**
   - Click **"Go to Email Automation System (unsafe)"**
   - This is safe - it's YOUR app!
4. Click **"Allow"** to grant permissions
5. Browser will show "The authentication flow has completed"
6. Close the browser
7. Terminal will show: ✅ Authentication successful!

**A file called `token.pickle` will be created** - this saves your credentials so you don't need to authenticate every time.

---

### Step 8: Run Gmail Automation

```bash
# Process unread emails from Gmail
python main_gmail.py

# Process up to 5 emails
python main_gmail.py --max 5

# Mark as read after processing
python main_gmail.py --mark-read

# Add 'PROCESSED' label
python main_gmail.py --add-label

# All options together
python main_gmail.py --max 5 --mark-read --add-label
```

---

## 📁 File Structure After Setup

```
Email/
├── credentials.json        ← OAuth2 credentials (DO NOT COMMIT!)
├── token.pickle           ← Saved authentication (DO NOT COMMIT!)
├── main_gmail.py          ← Gmail automation script
├── src/
│   └── gmail_fetcher.py   ← Gmail API client
└── gmail_results/         ← Processed email results (auto-created)
    ├── gmail_result_xxx.json
    └── gmail_result_yyy.json
```

---

## 🔒 Security & Privacy

### **Important Files (DO NOT COMMIT TO GIT!):**

- `credentials.json` - Your OAuth2 credentials
- `token.pickle` - Your authentication token

These files are already in `.gitignore`, but be careful!

### **What Permissions Does the App Have?**

- **Read emails:** Can read your emails
- **Modify emails:** Can mark as read and add labels
- **Cannot:** Send emails, delete emails, or access other Google services

### **How to Revoke Access:**

1. Go to: https://myaccount.google.com/permissions
2. Find "Email Automation System"
3. Click "Remove Access"

---

## 🐛 Troubleshooting

### Error: "credentials.json not found"

**Solution:**
- Make sure you downloaded the credentials file
- Rename it to exactly `credentials.json`
- Place it in the project root directory

---

### Error: "The file token.pickle is invalid"

**Solution:**
```bash
# Delete the token file and re-authenticate
del token.pickle
python src/gmail_fetcher.py
```

---

### Error: "Access blocked: This app's request is invalid"

**Solution:**
- Make sure you added your email as a test user
- Go to OAuth consent screen and verify test users
- Try creating new credentials

---

### Error: "Gmail API has not been used in project"

**Solution:**
- Go back to Google Cloud Console
- Make sure Gmail API is enabled
- Wait a few minutes and try again

---

### Browser doesn't open for authentication

**Solution:**
```bash
# The URL will be printed in terminal
# Copy and paste it into your browser manually
```

---

### "No unread emails found"

**Solution:**
- This is normal if you don't have unread emails!
- Send yourself a test email
- Or mark some emails as unread in Gmail
- Then run the script again

---

## 🎓 Understanding OAuth2 Flow

**First time:**
1. App opens browser
2. You sign in to Google
3. You grant permissions
4. Google gives app a token
5. Token saved to `token.pickle`

**Next times:**
1. App reads `token.pickle`
2. Uses saved token
3. No browser needed!
4. Token auto-refreshes if expired

---

## 📊 What the System Does

```
Gmail Account
    ↓
[Fetch Unread Emails]
    ↓
[Process Through AI Pipeline]
    ├─ Classify
    ├─ Summarize
    ├─ Extract Entities
    └─ Route
    ↓
[Save Results]
    ↓
[Mark as Read] (optional)
    ↓
[Add Label] (optional)
```

---

## 🚀 Advanced Usage

### Process Specific Labels

Edit `src/gmail_fetcher.py` line 152:
```python
# Instead of 'is:unread', use:
q='label:important is:unread'  # Only important unread
q='from:customer@example.com'  # From specific sender
q='subject:urgent'              # With specific subject
```

### Auto-Run Every Hour

**Windows Task Scheduler:**
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily, repeat every 1 hour
4. Action: Start a program
5. Program: `C:\Users\satya sai\OneDrive\Desktop\Email\venv\Scripts\python.exe`
6. Arguments: `main_gmail.py --mark-read --add-label`
7. Start in: `C:\Users\satya sai\OneDrive\Desktop\Email`

---

## 💡 Tips for Interviews

**You can say:**

"I integrated Gmail API with OAuth2 authentication to automatically fetch and process emails. The system:
- Authenticates securely using OAuth2
- Fetches unread emails in real-time
- Processes them through the AI pipeline
- Marks as read and adds labels automatically
- Saves results for audit trail

This creates a fully automated email processing workflow that requires zero manual intervention."

---

## 📚 Additional Resources

- **Gmail API Docs:** https://developers.google.com/gmail/api
- **OAuth2 Guide:** https://developers.google.com/identity/protocols/oauth2
- **Python Quickstart:** https://developers.google.com/gmail/api/quickstart/python

---

## ✅ Success Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] OAuth consent screen configured
- [ ] Test user added (your email)
- [ ] OAuth credentials created
- [ ] credentials.json downloaded and placed in project
- [ ] Gmail API libraries installed
- [ ] Authentication successful (token.pickle created)
- [ ] Test run successful
- [ ] Processed at least one email

---

**Congratulations!** 🎉 You now have a fully automated Gmail processing system!

Next: Run `python main_gmail.py` and watch it process your emails automatically!