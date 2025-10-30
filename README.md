# 🎭 NicheChat

NicheChat is an innovative chat application that connects users based on their answers to polarizing questions that divide society.

## 🌟 Features

- **Early Chat Access**: Start chatting after answering just 1 question with "Chat Now" button
- **Dynamic Room Levels**: Switch between Shallow (first 3 choices) and Deep (all choices) rooms anytime
- **Flexible Grouping**: Join broader or more specific conversations based on your preferences
- **Real-time Messaging**: Instant chat with Socket.IO
- **Modern UI**: Beautiful and responsive interface built with TailwindCSS
- **User Tracking**: View active user count in rooms
- **Typing Indicators**: See when others are typing
- **MD5 Hashed Rooms**: Private room identifiers with security keyword for unique choice combinations

## 🎯 How It Works?

1. Enter your username
2. Answer 29 different polarizing choice questions (text-only):
3. Use "Chat Now" to start chatting after any question, or complete all for Deep room access
4. Switch between Shallow (broader) and Deep (specific) rooms anytime during chat
5. Connect with like-minded people in your preferred conversation level

## 🚀 Installation

### Requirements

- Python 3.8 or higher

### Steps

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start the application:
```bash
python app.py
```

3. Open your browser at:
```
http://localhost:5001
```

## 🛠️ Technologies

### Backend
- **Flask**: Web framework
- **Flask-SocketIO**: WebSocket support
- **Python**: Main programming language

### Frontend
- **TailwindCSS**: Modern and responsive UI
- **Socket.IO Client**: Real-time communication
- **Vanilla JavaScript**: Frontend logic

## 📁 Project Structure

```
nichechat/
├── app.py                 # Main Flask application
├── templates/
│   └── index.html        # Frontend HTML
├── requirements.txt       # Python dependencies
└── README.md             # Documentation
```

## 🎨 Customization

### Adding New Questions

You can add new questions to the `QUESTIONS` list in `app.py`:

```python
QUESTIONS = [
    {
        "id": 1,
        "question": "New question?",
        "option_a": "Option A",
        "option_b": "Option B"
    },
    # ...
]
```

### Changing Port

You can change the port number in the last line of `app.py`:

```python
socketio.run(app, debug=True, host='0.0.0.0', port=5001)
```

## 🔒 Security

- `SECRET_KEY` should be set as environment variable in production
- Debug mode should be disabled in production
- CORS settings should be adjusted according to needs

## 📝 License

This project is open source and freely usable.

## 🤝 Contributing

1. Fork
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🐛 Known Issues

- Messages are not stored in database (only kept in memory during runtime)
- No user authentication

## 🚧 Future Features

- [ ] Database integration
- [ ] User authentication
- [ ] Private room creation
- [ ] Message history storage
- [ ] Emojis and GIF support
- [ ] User profiles
- [ ] Moderation tools

---

Happy chatting! 💬
