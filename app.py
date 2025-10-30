from flask import Flask, render_template, request, session
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime
import json
import os
import hashlib

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
socketio = SocketIO(app, cors_allowed_origins="*")

# Global ikili karar soruları (text mod) - pruned and renumbered
QUESTIONS = [
    {"id": 1,  "question": "Toilet paper orientation?",           "option_a": "Over (forward)",           "option_b": "Under (backward)"},
    {"id": 2,  "question": "Pineapple on pizza?",                 "option_a": "OK",                        "option_b": "No, it's wrong"},
    {"id": 3,  "question": "Cereal before milk?",                 "option_a": "Cereal first",               "option_b": "Milk first"},
    {"id": 4,  "question": "Coffee or tea?",                      "option_a": "Coffee",                     "option_b": "Tea"},
    {"id": 5,  "question": "Pizza crust?",                        "option_a": "Eat it all",                 "option_b": "Leave the crust"},
    {"id": 6,  "question": "Book folding?",                       "option_a": "Dog-ear pages",              "option_b": "Never fold books"},
    {"id": 7,  "question": "Personality type?",                    "option_a": "Introvert",                  "option_b": "Extrovert"},
    {"id": 8,  "question": "Living preference?",                   "option_a": "City",                       "option_b": "Nature"},
    {"id": 9,  "question": "Daily rhythm?",                        "option_a": "Early bird",                 "option_b": "Night owl"},
    {"id": 10, "question": "Season favorite?",                     "option_a": "Summer",                     "option_b": "Winter"},
    {"id": 11, "question": "Entertainment medium?",                "option_a": "Books",                      "option_b": "Movies"},
    {"id": 12, "question": "Home style?",                          "option_a": "Minimalist",                 "option_b": "Maximalist"},
    {"id": 13, "question": "Travel mode?",                         "option_a": "Plane",                      "option_b": "Train"},
    {"id": 14, "question": "Social event?",                        "option_a": "Party",                      "option_b": "Quiet gathering"},
    {"id": 15, "question": "Shopping habit?",                      "option_a": "Online",                     "option_b": "In-store"},
    {"id": 16, "question": "Pet preference?",                      "option_a": "Cats",                       "option_b": "Dogs"},
    {"id": 17, "question": "Vacation destination?",                "option_a": "Beach",                      "option_b": "Mountains"},
    {"id": 18, "question": "Morning beverage?",                    "option_a": "Coffee",                     "option_b": "Tea"},
    {"id": 19, "question": "Smartphone OS?",                       "option_a": "Android",                    "option_b": "iOS"},
    {"id": 20, "question": "Reading format?",                      "option_a": "Physical books",             "option_b": "E-books"},
    {"id": 21, "question": "Bed making habit?",                    "option_a": "Every day",                  "option_b": "Only when needed"},
    {"id": 22, "question": "Chocolate type?",                      "option_a": "Milk",                       "option_b": "Dark"},
    {"id": 23, "question": "Payment method?",                       "option_a": "Cash",                       "option_b": "Card"},
    {"id": 24, "question": "Vacation style?",                       "option_a": "Planned",                    "option_b": "Spontaneous"},
    {"id": 25, "question": "Texting style?",                        "option_a": "Voice notes",                "option_b": "Typing"},
    {"id": 26, "question": "Pasta sauce?",                          "option_a": "Tomato-based",               "option_b": "Cream-based"},
    {"id": 27, "question": "Water temp for shower?",                "option_a": "Hot",                        "option_b": "Cold"},
    {"id": 28, "question": "Alarm style?",                          "option_a": "Multiple alarms",            "option_b": "Single alarm"},
    {"id": 29, "question": "Notebook style?",                        "option_a": "Lined",                      "option_b": "Dot grid"}
]

# Aktif odalar ve mesajlar
rooms = {}
room_messages = {}

def get_room_name(choices):
    """Kullanıcı seçimlerine göre tam MD5 hash oda adı oluştur"""
    if not choices:
        return "lobby"
    
    # Seçimleri string'e çevir ve hash'le
    choices_str = "-".join(choices)
    secure_str = f"kurdela-{choices_str}"
    hash_object = hashlib.md5(secure_str.encode())
    return hash_object.hexdigest()

def get_shallow_room_name(choices):
    """İlk 3 seçime göre yüzeysel oda adı oluştur"""
    if not choices or len(choices) < 3:
        return "lobby"
    
    # Sadece ilk 3 seçimi kullan
    shallow_choices = choices[:3]
    choices_str = "-".join(shallow_choices)
    secure_str = f"kurdela-shallow-{choices_str}"
    hash_object = hashlib.md5(secure_str.encode())
    return hash_object.hexdigest()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/questions')
def get_questions():
    return {"questions": QUESTIONS}

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')

@socketio.on('join_room')
def handle_join_room(data):
    """Kullanıcı seçimlerine göre odaya katıl"""
    choices = data.get('choices', [])
    username = data.get('username', 'Anonim')
    
    room_name = get_room_name(choices)
    join_room(room_name)
    
    # Oda bilgilerini güncelle
    if room_name not in rooms:
        rooms[room_name] = {
            'users': [],
            'choices': choices,
            'created_at': datetime.now().isoformat()
        }
        room_messages[room_name] = []
    
    # Kullanıcıyı odaya ekle
    user_info = {
        'sid': request.sid,
        'username': username,
        'joined_at': datetime.now().isoformat()
    }
    
    if user_info not in rooms[room_name]['users']:
        rooms[room_name]['users'].append(user_info)
    
    # Oda bilgilerini gönder
    emit('room_joined', {
        'room': room_name,
        'choices': choices,
        'user_count': len(rooms[room_name]['users']),
        'messages': room_messages[room_name][-50:]  # Son 50 mesaj
    })
    
    # Diğer kullanıcılara bildir
    emit('user_joined', {
        'username': username,
        'user_count': len(rooms[room_name]['users']),
        'timestamp': datetime.now().isoformat()
    }, room=room_name, include_self=False)

@socketio.on('send_message')
def handle_message(data):
    """Mesaj gönder"""
    room_name = data.get('room')
    username = data.get('username', 'Anonim')
    message = data.get('message', '').strip()
    
    if not message or not room_name:
        return
    
    message_data = {
        'username': username,
        'message': message,
        'timestamp': datetime.now().isoformat()
    }
    
    # Mesajı kaydet
    if room_name not in room_messages:
        room_messages[room_name] = []
    room_messages[room_name].append(message_data)
    
    # Mesajı odaya gönder
    emit('new_message', message_data, room=room_name)

@socketio.on('leave_room')
def handle_leave_room(data):
    """Odadan ayrıl"""
    room_name = data.get('room')
    username = data.get('username', 'Anonim')
    
    if room_name:
        leave_room(room_name)
        
        # Kullanıcıyı odadan çıkar
        if room_name in rooms:
            rooms[room_name]['users'] = [
                u for u in rooms[room_name]['users'] 
                if u['sid'] != request.sid
            ]
            
            # Diğer kullanıcılara bildir
            emit('user_left', {
                'username': username,
                'user_count': len(rooms[room_name]['users']),
                'timestamp': datetime.now().isoformat()
            }, room=room_name)

@socketio.on('typing')
def handle_typing(data):
    """Yazıyor bildirimi"""
    room_name = data.get('room')
    username = data.get('username', 'Anonim')
    
    if room_name:
        emit('user_typing', {'username': username}, room=room_name, include_self=False)

@socketio.on('switch_to_shallow')
def handle_switch_to_shallow(data):
    """Yüzeysel odaya geçiş"""
    choices = data.get('choices', [])
    username = data.get('username', 'Anonim')
    old_room = data.get('old_room')
    
    # Eski odadan ayrıl
    if old_room:
        leave_room(old_room)
        
        # Kullanıcıyı eski odadan çıkar
        if old_room in rooms:
            rooms[old_room]['users'] = [
                u for u in rooms[old_room]['users'] 
                if u['sid'] != request.sid
            ]
            
            # Eski odaya bildir
            emit('user_left', {
                'username': username,
                'user_count': len(rooms[old_room]['users']),
                'timestamp': datetime.now().isoformat()
            }, room=old_room)
    
    # Yeni yüzeysel odaya katıl
    shallow_room = get_shallow_room_name(choices)
    join_room(shallow_room)
    
    # Yüzeysel oda bilgilerini güncelle
    if shallow_room not in rooms:
        rooms[shallow_room] = {
            'users': [],
            'choices': choices[:3],  # Sadece ilk 3 seçim
            'created_at': datetime.now().isoformat(),
            'is_shallow': True
        }
        room_messages[shallow_room] = []
    
    # Kullanıcıyı yeni odaya ekle
    user_info = {
        'sid': request.sid,
        'username': username,
        'joined_at': datetime.now().isoformat()
    }
    
    if user_info not in rooms[shallow_room]['users']:
        rooms[shallow_room]['users'].append(user_info)
    
    # Yeni oda bilgilerini gönder
    emit('room_switched', {
        'room': shallow_room,
        'is_shallow': True,
        'choices': choices[:3],
        'user_count': len(rooms[shallow_room]['users']),
        'messages': room_messages[shallow_room][-50:]
    })
    
    # Yeni odaya bildir
    emit('user_joined', {
        'username': username,
        'user_count': len(rooms[shallow_room]['users']),
        'timestamp': datetime.now().isoformat()
    }, room=shallow_room, include_self=False)

@socketio.on('switch_to_deep')
def handle_switch_to_deep(data):
    """Deep odaya geçiş"""
    choices = data.get('choices', [])
    username = data.get('username', 'Anonim')
    old_room = data.get('old_room')
    
    # Eski odadan ayrıl
    if old_room:
        leave_room(old_room)
        
        # Kullanıcıyı eski odadan çıkar
        if old_room in rooms:
            rooms[old_room]['users'] = [
                u for u in rooms[old_room]['users'] 
                if u['sid'] != request.sid
            ]
            
            # Eski odaya bildir
            emit('user_left', {
                'username': username,
                'user_count': len(rooms[old_room]['users']),
                'timestamp': datetime.now().isoformat()
            }, room=old_room)
    
    # Deep odaya katıl
    deep_room = get_room_name(choices)
    join_room(deep_room)
    
    # Deep oda bilgilerini güncelle
    if deep_room not in rooms:
        rooms[deep_room] = {
            'users': [],
            'choices': choices,  # Tüm seçimler
            'created_at': datetime.now().isoformat(),
            'is_shallow': False
        }
        room_messages[deep_room] = []
    
    # Kullanıcıyı yeni odaya ekle
    user_info = {
        'sid': request.sid,
        'username': username,
        'joined_at': datetime.now().isoformat()
    }
    
    if user_info not in rooms[deep_room]['users']:
        rooms[deep_room]['users'].append(user_info)
    
    # Yeni oda bilgilerini gönder
    emit('room_switched', {
        'room': deep_room,
        'is_shallow': False,
        'choices': choices,
        'user_count': len(rooms[deep_room]['users']),
        'messages': room_messages[deep_room][-50:]
    })
    
    # Yeni odaya bildir
    emit('user_joined', {
        'username': username,
        'user_count': len(rooms[deep_room]['users']),
        'timestamp': datetime.now().isoformat()
    }, room=deep_room, include_self=False)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    socketio.run(app, debug=False, host='0.0.0.0', port=port)
