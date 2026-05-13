# 🔒 GitHub Security Guide - Protecting Your API Keys

## ⚠️ CRITICAL: What NOT to Commit to GitHub

### 🚨 **NEVER COMMIT THESE FILES:**

```
❌ .env                    # Contains your API keys
❌ credentials.json        # Gmail OAuth credentials
❌ token.pickle           # Gmail authentication token
❌ token.json             # Alternative token format
❌ gmail_results/         # May contain sensitive email data
```

**Why?** These files contain:
- Your Gemini API key
- Gmail OAuth credentials
- Authentication tokens
- Potentially sensitive email content

**If exposed:** Anyone can use your API keys, access your Gmail, and rack up charges!

---

## ✅ What's Already Protected

Good news! Your `.gitignore` file already protects these files:

```bash
# Check what's ignored
cat .gitignore
```

You should see:
```
.env
credentials.json
token.pickle
token.json
gmail_results/
```

---

## 🔍 Before Committing: Security Checklist

### **Step 1: Verify .gitignore is Working**

```bash
# Check what Git will commit
git status

# You should NOT see:
# - .env
# - credentials.json
# - token.pickle
# - gmail_results/
```

### **Step 2: Check for Accidentally Committed Secrets**

```bash
# Search for API keys in your code
git grep -i "AIzaSy"
git grep -i "api_key"
git grep -i "GEMINI_API_KEY"

# Should only find references in:
# - .env.example (template)
# - Documentation files
# - NOT in .env (actual keys)
```

### **Step 3: Remove Sensitive Data from .env**

**Before committing, your `.env` should look like:**

```bash
# WRONG - Contains real key
GEMINI_API_KEY=  ❌

# RIGHT - Use placeholder
GEMINI_API_KEY=your_gemini_api_key_here  ✅
```

**But wait!** Don't edit `.env` - it's already in `.gitignore`!

Instead, make sure `.env.example` has placeholders:

```bash
# .env.example (safe to commit)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash-latest
```

---

## 🛡️ Step-by-Step: Safe GitHub Commit

### **Method 1: First Time Setup (Recommended)**

```bash
# 1. Initialize Git (if not already done)
git init

# 2. Verify .gitignore is in place
cat .gitignore

# 3. Check what will be committed
git status

# 4. Add files (sensitive files will be ignored automatically)
git add .

# 5. Verify no sensitive files are staged
git status

# You should see:
# - README.md ✅
# - src/*.py ✅
# - requirements.txt ✅
# - .gitignore ✅
# - .env.example ✅
#
# You should NOT see:
# - .env ❌
# - credentials.json ❌
# - token.pickle ❌

# 6. Commit
git commit -m "Initial commit: AI Email Automation System"

# 7. Add remote (your GitHub repo)
git remote add origin https://github.com/yourusername/email-automation.git

# 8. Push
git push -u origin main
```

---

### **Method 2: If You Already Committed Secrets (URGENT FIX)**

**If you accidentally committed API keys:**

```bash
# 1. Remove sensitive files from Git history
git rm --cached .env
git rm --cached credentials.json
git rm --cached token.pickle

# 2. Commit the removal
git commit -m "Remove sensitive files"

# 3. Make sure .gitignore is correct
cat .gitignore

# 4. Push
git push
```

**⚠️ IMPORTANT:** If you already pushed to GitHub:
1. **Revoke your API keys immediately!**
   - Gemini: https://makersuite.google.com/app/apikey
   - Gmail: https://console.cloud.google.com/apis/credentials
2. **Generate new keys**
3. **Update your local `.env` file**

---

## 📋 Complete Pre-Commit Checklist

Before every `git push`, verify:

- [ ] `.env` is in `.gitignore`
- [ ] `credentials.json` is in `.gitignore`
- [ ] `token.pickle` is in `.gitignore`
- [ ] `gmail_results/` is in `.gitignore`
- [ ] Run `git status` - no sensitive files listed
- [ ] `.env.example` has placeholders only
- [ ] No API keys in code comments
- [ ] No hardcoded credentials anywhere

---

## 🔐 Additional Security Best Practices

### **1. Use Environment Variables (Already Done!)**

✅ Your code already uses:
```python
api_key = os.getenv("GEMINI_API_KEY")
```

❌ Never hardcode:
```python
api_key = "AIzaSyDrSNsK2ttTccRZCEDUayl2hueOpo_sqyg"  # NEVER DO THIS!
```

### **2. Provide Template Files**

✅ You have `.env.example`:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Users copy and fill in their own keys:
```bash
cp .env.example .env
# Then edit .env with real keys
```

### **3. Document Security in README**

✅ Already done! Your README mentions:
- How to get API keys
- Where to put them (.env file)
- That .env is not committed

### **4. Add Security Warning**

Add this to your README:
```markdown
## ⚠️ Security Warning

**NEVER commit these files to GitHub:**
- `.env` - Contains your API keys
- `credentials.json` - Gmail OAuth credentials
- `token.pickle` - Authentication token

These files are already in `.gitignore` for your protection.
```

---

## 🚨 What to Do If You Exposed Secrets

### **If you accidentally pushed API keys to GitHub:**

**Immediate Actions:**

1. **Revoke Gemini API Key:**
   - Go to: https://makersuite.google.com/app/apikey
   - Delete the exposed key
   - Create a new one
   - Update your local `.env`

2. **Revoke Gmail Credentials:**
   - Go to: https://console.cloud.google.com/apis/credentials
   - Delete the exposed OAuth client
   - Create a new one
   - Download new `credentials.json`

3. **Remove from Git History:**
   ```bash
   # Use BFG Repo Cleaner or git filter-branch
   # Or simply delete the repo and start fresh
   ```

4. **Force Push (if needed):**
   ```bash
   git push --force
   ```

5. **Monitor for Abuse:**
   - Check your API usage
   - Look for unexpected charges
   - Enable billing alerts

---

## 📝 Safe Files to Commit

### ✅ **Safe to Commit:**

```
✅ README.md
✅ SETUP_GUIDE.md
✅ LEARNING_GUIDE.md
✅ GMAIL_SETUP.md
✅ requirements.txt
✅ .gitignore
✅ .env.example (with placeholders!)
✅ src/*.py (all Python files)
✅ config/*.py
✅ sample_data/*.txt
✅ main.py
✅ main_gmail.py
```

### ❌ **NEVER Commit:**

```
❌ .env (real API keys)
❌ credentials.json (OAuth secrets)
❌ token.pickle (auth tokens)
❌ token.json (auth tokens)
❌ gmail_results/ (may have sensitive data)
❌ Any file with "secret", "key", "token" in name
❌ Any file with actual API keys
```

---

## 🔍 How to Verify Before Pushing

### **Quick Check Script:**

```bash
# Check for sensitive patterns
git diff --cached | grep -i "AIzaSy"
git diff --cached | grep -i "api_key.*="

# If these return anything, DON'T PUSH!
```

### **Manual Verification:**

```bash
# 1. See what's staged
git status

# 2. Review changes
git diff --cached

# 3. Look for sensitive data
# Search for: AIzaSy, api_key, credentials, token

# 4. If clean, push
git push
```

---

## 📚 GitHub Security Features

### **Enable These on GitHub:**

1. **Secret Scanning** (Free for public repos)
   - Automatically detects committed secrets
   - Alerts you if API keys are found

2. **Dependabot Alerts**
   - Notifies about vulnerable dependencies
   - Suggests updates

3. **Branch Protection**
   - Require reviews before merging
   - Prevent force pushes

---

## 🎓 For Your Resume/Interviews

You can mention:

**"I implemented security best practices including:**
- Environment variable management for API keys
- .gitignore configuration to prevent credential exposure
- Template files (.env.example) for safe sharing
- OAuth2 for secure authentication
- No hardcoded secrets in codebase"

This shows you understand **production security practices**!

---

## ✅ Final Security Checklist

Before pushing to GitHub:

- [ ] `.gitignore` includes all sensitive files
- [ ] `.env` has real keys (NOT committed)
- [ ] `.env.example` has placeholders (IS committed)
- [ ] No API keys in code
- [ ] No credentials in comments
- [ ] `git status` shows no sensitive files
- [ ] Tested that `.gitignore` works
- [ ] README warns about security
- [ ] Documentation explains setup without exposing secrets

---

## 🚀 Quick Commands Reference

```bash
# Check what will be committed
git status

# Check what's ignored
git status --ignored

# Search for API keys in staged files
git diff --cached | grep -i "AIzaSy"

# Remove accidentally staged file
git reset HEAD .env

# Remove from Git but keep locally
git rm --cached .env

# Verify .gitignore works
git check-ignore -v .env
# Should output: .gitignore:X:.env    .env
```

---

## 💡 Pro Tips

1. **Never disable .gitignore** for sensitive files
2. **Use separate API keys** for development and production
3. **Rotate keys regularly** (every 3-6 months)
4. **Enable billing alerts** on Google Cloud
5. **Review commits** before pushing
6. **Use GitHub's secret scanning**
7. **Keep .env.example updated** with new variables

---

## 🎯 Summary

**Your project is already secure IF:**
- ✅ You don't edit `.gitignore`
- ✅ You don't force-add ignored files
- ✅ You verify `git status` before pushing
- ✅ You keep real keys in `.env` (which is ignored)
- ✅ You only commit `.env.example` (with placeholders)

**The `.gitignore` file protects you automatically!**

Just follow the checklist before each push and you're safe! 🔒