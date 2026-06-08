from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
import re

app=Flask(__name__)
app.secret_key="SUPER_SECRET_KEY"

DB_NAME="database_palestra.db"


def connessione_db():
    conn=sqlite3.connect(DB_NAME)
    conn.row_factory=sqlite3.Row
    return conn

def crea_database():
    conn=connessione_db()
    cursor=conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
''')
    
    cursor.execute("SELECT * FROM admin WHERE email=?", ("admin@gmail.com",))

    if cursor.fetchone() is None:
        cursor.execute('''
            INSERT INTO admin (nome, email, password)
            VALUES (?, ?, ?)
        ''',(
            "Admin",
            "admin@gmail.com",
            "admin123"
        ))          

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS utenti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            abbonamento TEXT NOT NULL,
            obiettivo TEXT NOT NULL,
            livello TEXT NOT NULL
        )
''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS allenamenti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            utente_id INTEGER NOT NULL,
            nome_programma TEXT NOT NULL,
            descrizione TEXT NOT NULL,
            tipo TEXT NOT NULL,
            FOREIGN KEY (utente_id) REFERENCES utenti(id)
        )
''')
    
    conn.commit()
    conn.close()

crea_database()

def genera_allenamento(obiettivo, livello):
    if obiettivo=='massa':
        if livello=='principiante':
            return {
                'nome': 'Massa livello Principiante',
                'tipo': 'principiante',
                'descrizione': '''
Lunedì:
- Panca 3x10
- Squat 2x8
- Lat machine 3x8

Mercoledì:
- Military Press 3x10
- Leg press 3x8
- Curl bilanciere 2x8

Venerdì:
- Stacchi 3x10
- Dip parallele 3x8
- French press 2x8
- Addominali 3x20
'''      
            }

        elif livello=='intermedio':
            return {
                'nome': 'Massa livello Intermedio',
                'tipo': 'intermedio',
                'descrizione': '''
Lunedì (Push):
- Panca 4x8-8-6-6
- Lento avanti 5x4
- Push down con corda 5x10-8-8-6-6

Mercoledì (Pull):
- Trazioni alla sbarra 4x8-8-6-6
- Lat machine 5x4
- Rematore bilanciere 5x10-8-8-6-6

Venerdì (Legs):
- Leg press 4x8-8-6-6
- Leg extension 5x4
- Leg curl 5x10-8-8-6-6
- Calf machine 3x20
'''      
            }

        elif livello=='avanzato':
            return {
                'nome': 'Massa livello Avanzato',
                'tipo': 'avanzato',
                'descrizione': '''
Lunedì (Push):
- Distensioni panca inclinata (30°) 4x8-8-6-6
- Alzate laterali ai cavi 5x8
- French press 5x10-8-8-6-6

Martedì (Pull):
- Rematore con bilanciere 4x8-8-6-6
- Curl con bilanciere asta dritta 5x4
- Face pull 5x10-8-8-6-6

Mercoledì (Legs):
- Squat 4x8-8-6-6
- Hack press 5x4
- Stacchi a gambe tese con bilanciere 5x10-8-8-6-6
- Calf machine 3x20

Giovedì (Push):
- Panca 4x8-8-6-6
- Lento avanti 5x4
- Push down con corda 5x10-8-8-6-6

Venerdì (Pull):
- Trazioni alla sbarra 4x8-8-6-6
- Lat machine 5x4
- Rematore bilanciere 5x10-8-8-6-6

Sabato (Legs):
- Leg press 4x8-8-6-6
- Leg extension 5x4
- Leg curl 5x10-8-8-6-6
- Calf machine 3x20
'''      
            }
            
    elif obiettivo=='dimagrimento':
        return {
            'nome': 'Dimagrimento',
            'tipo': 'dimagrimento',
            'descrizione': 'Circuito total body + cardio 30 min'
            }
    
    elif obiettivo=='forza':
        return {
            'nome': 'Forza',
            'tipo': 'forza',
            'descrizione': '5x5 Panca, Stacco, Squat'
            }
    
    
    return {
        'nome': 'Programma Base',
        'tipo': 'principiante',
        'descrizione': 'Allenamento generico'
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/registrazione', methods=['GET','POST'])
def registrazione():
    if request.method=='POST':
        nome=request.form.get('nome', '').strip()
        email=request.form.get('email', '').strip().lower()
        password=request.form.get('password', '')
        abbonamento=request.form.get('abbonamento')
        obiettivo=request.form.get('obiettivo')
        livello=request.form.get('livello')

        if not abbonamento or not obiettivo or not livello:
            flash('Seleziona tutti i campi richiesti!', 'error')
            return redirect('/registrazione')

        regex_email=r'^[\w+\.-]+@[\w\.-]+\.\w+$'

        if not re.match(regex_email, email):
            flash('Email non valida!', 'error')
            return redirect('/registrazione')
        
        if len(password)<6:
            flash('Password troppo corta!', 'error')
            return redirect('/registrazione')

        try:
            with sqlite3.connect(DB_NAME) as conn:
                cursor=conn.cursor()

                cursor.execute('''
                    INSERT INTO utenti (nome, email, password, abbonamento, obiettivo, livello)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    nome,
                    email,
                    password,
                    abbonamento,
                    obiettivo,
                    livello
                ))

                utente_id=cursor.lastrowid

                scheda=genera_allenamento(obiettivo, livello)
                cursor.execute('''
                    INSERT INTO allenamenti (utente_id, nome_programma, descrizione, tipo)
                    VALUES (?, ?, ?, ?)
                ''', (utente_id,
                      scheda['nome'],
                      scheda['descrizione'],
                      scheda['tipo']
                ))              
                
                conn.commit()

                flash('Registrazione completata!', 'success')
                return redirect('/login')
        
        except sqlite3.IntegrityError:
            flash('Utente già registrato!', 'error')
            return redirect('/registrazione')
        
        except Exception as e:
            flash(f'Errore: {e}', 'error')
            return redirect('/registrazione')
        
    return render_template('registrazione.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email', '').strip().lower()
        password=request.form.get('password')

        conn=connessione_db()
        cursor=conn.cursor()

        cursor.execute('''
            SELECT * FROM admin
            WHERE email=? AND password=?
       ''', (email, password))
        
        admin=cursor.fetchone()

        if admin:
            session['utente_id']=admin['id']
            session['nome']=admin['nome']
            session['ruolo']='admin'

            conn.close()
            return redirect(url_for('admin_dashboard'))

        cursor.execute('''
            SELECT * FROM utenti
            WHERE email=? AND password=?
       ''', (email, password))
        
        utente=cursor.fetchone()

        if utente:
            session['utente_id']=utente['id']
            session['nome']=utente['nome']
            session['ruolo']='utente'

            conn.close()
            return redirect('/dashboard')
        
        conn.close()
        
        flash('Credenziali errate!', 'error')
        return redirect('/login')

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if session.get('ruolo') not in ['utente', 'admin']:
        flash('Accesso negato!')
        return redirect('/login')
    
    return render_template('dashboard.html')

@app.route('/admin')
def admin_dashboard():
    if 'utente_id' not in session:
        return redirect('/login')

    if session.get('ruolo')!='admin':
        flash('Accesso riservato agli amministratori!')
        return redirect('/dashboard')
    
    conn=connessione_db()
    cursor=conn.cursor()

    cursor.execute('SELECT * FROM utenti')
    lista_utenti=cursor.fetchall()

    conn.close()

    return render_template('admin.html', utenti=lista_utenti)

@app.route('/utenti')
def utenti():
    if 'utente_id' not in session:
        return redirect(url_for('login'))
    
    if session.get('ruolo') !='admin':
        flash('Accesso negato!')
        return redirect(url_for('dashboard'))
    
    conn=connessione_db()
    cursor=conn.cursor()

    cursor.execute('SELECT * FROM utenti')
    lista_utenti=cursor.fetchall()
    
    conn.close()

    return render_template('utenti.html', utenti=lista_utenti)

@app.route('/admin/allenamenti')
def admin_allenamenti():
    if 'utente_id' not in session:
        return redirect('/login')
    
    if session.get('ruolo') != 'admin':
        return redirect('/dashboard')

    conn = connessione_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT allenamenti.id,
               utenti.nome AS utente_nome,
               allenamenti.nome_programma,
               allenamenti.tipo,
               allenamenti.descrizione
        FROM allenamenti
        JOIN utenti ON utenti.id = allenamenti.utente_id
    """)

    allenamenti = cursor.fetchall()

    conn.close()

    return render_template('admin_allenamenti.html', allenamenti=allenamenti)

@app.route('/admin/allenamento/<int:allenamento_id>')
def admin_vedi_allenamento(allenamento_id):
    if 'utente_id' not in session or session.get('ruolo') != 'admin':
        flash('Accesso riservato agli amministratori!')
        return redirect('/login')

    conn = connessione_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT allenamenti.id,
               utenti.nome AS utente_nome,
               allenamenti.nome_programma,
               allenamenti.tipo,
               allenamenti.descrizione
        FROM allenamenti
        JOIN utenti ON utenti.id = allenamenti.utente_id
        WHERE allenamenti.id = ?
    """, (allenamento_id,))

    allenamento = cursor.fetchone()
    conn.close()

    if not allenamento:
        flash("Allenamento non trovato!")
        return redirect('/admin/allenamenti')

    return render_template('admin_vedi_allenamento.html', allenamento=allenamento)

@app.route('/allenamenti')
def allenamenti():
    if 'utente_id' not in session:
        return redirect('/login')

    conn = connessione_db()
    cursor = conn.cursor()

    if session.get('ruolo') == 'admin':

        cursor.execute("""
            SELECT allenamenti.id,
                   utenti.nome AS utente_nome,
                   allenamenti.nome_programma,
                   allenamenti.tipo,
                   allenamenti.descrizione
            FROM allenamenti
            JOIN utenti ON utenti.id = allenamenti.utente_id
        """)
        allenamenti = cursor.fetchall()
        conn.close()
        return render_template('admin_allenamenti.html', allenamenti=allenamenti)
    else:

        cursor.execute('SELECT * FROM allenamenti WHERE utente_id=?', (session['utente_id'],))
        allenamento = cursor.fetchone()
        conn.close()
        return render_template('allenamenti.html', allenamento=allenamento)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__=='__main__':
    app.run(debug=True)