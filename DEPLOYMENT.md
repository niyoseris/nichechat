# NicheChat Deployment

## Railway Deployment (Recommended)
1. Go to [Railway.app](https://railway.app)
2. Sign up/login with GitHub
3. Click 'New Project' → 'Deploy from GitHub'
4. Connect your GitHub repo (or upload files)
5. Railway will auto-detect Python and deploy
6. Your app will be live at: `https://your-app-name.railway.app`

## Heroku Deployment
1. Install Heroku CLI: `brew install heroku/brew/heroku`
2. Login: `heroku login`
3. Create app: `heroku create your-app-name`
4. Push to Heroku: `git push heroku main`
5. Open app: `heroku open`

## Local Testing
- Run: `python3 app.py`
- Access: `http://localhost:5001`

## Environment Variables
- PORT (auto-set by platforms)
- SECRET_KEY (set in production)
