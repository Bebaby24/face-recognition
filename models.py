import sqlite3
from datetime import datetime
import hashlib

def init_db():
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  surname TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  course TEXT NOT NULL,
                  Faculty TEXT NOT NULL,
                  password TEXT NOT NULL,
                  face_image TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS lecturers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  surname TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  Faculty TEXT NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS modules
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  code TEXT UNIQUE NOT NULL,
                  Faculty TEXT NOT NULL,
                  lecturer_id INTEGER NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (lecturer_id) REFERENCES lecturers (id))''')
    
    # Lecturer_modules table (many-to-many relationship)
    c.execute('''CREATE TABLE IF NOT EXISTS lecturer_modules
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  lecturer_id INTEGER NOT NULL,
                  module_id INTEGER NOT NULL,
                  assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (lecturer_id) REFERENCES lecturers (id),
                  FOREIGN KEY (module_id) REFERENCES modules (id),
                  UNIQUE(lecturer_id, module_id))''')
    
    # Student_modules table (many-to-many relationship)
    c.execute('''CREATE TABLE IF NOT EXISTS student_modules
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  module_id INTEGER NOT NULL,
                  final_mark REAL DEFAULT 0,
                  enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (student_id) REFERENCES students (id),
                  FOREIGN KEY (module_id) REFERENCES modules (id))''')

    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  module_id INTEGER NOT NULL,
                  session_date TEXT NOT NULL,
                  start_time TEXT NOT NULL,
                  end_time TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (module_id) REFERENCES modules (id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS attendance
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  module_id INTEGER NOT NULL,
                  session_id INTEGER NOT NULL,
                  status TEXT DEFAULT 'Absent',
                  attendance_time TIMESTAMP,
                  similarity_score REAL DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (student_id) REFERENCES students (id),
                  FOREIGN KEY (module_id) REFERENCES modules (id),
                  FOREIGN KEY (session_id) REFERENCES sessions (id))''')
    
    # Create indexes for better performance
    c.execute('CREATE INDEX IF NOT EXISTS idx_attendance_student_session ON attendance (student_id, session_id)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_student_modules_student ON student_modules (student_id)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_student_modules_module ON student_modules (module_id)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_lecturer_modules_lecturer ON lecturer_modules (lecturer_id)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_lecturer_modules_module ON lecturer_modules (module_id)')
    
    conn.commit()
    conn.close()

def update_db():
    """Update existing database to add new columns and tables"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    try:
        # Check if face_image column exists in students
        c.execute("PRAGMA table_info(students)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'face_image' not in columns:
            c.execute("ALTER TABLE students ADD COLUMN face_image TEXT")
            print("Added face_image column to students table")
        
        # Check if final_mark column exists in student_modules
        c.execute("PRAGMA table_info(student_modules)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'final_mark' not in columns:
            c.execute("ALTER TABLE student_modules ADD COLUMN final_mark REAL DEFAULT 0")
            print("Added final_mark column to student_modules table")
        
        # Check if similarity_score column exists in attendance
        c.execute("PRAGMA table_info(attendance)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'similarity_score' not in columns:
            c.execute("ALTER TABLE attendance ADD COLUMN similarity_score REAL DEFAULT 0")
            print("Added similarity_score column to attendance table")
        
        # Check if lecturer_modules table exists
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='lecturer_modules'")
        if not c.fetchone():
            c.execute('''CREATE TABLE lecturer_modules
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          lecturer_id INTEGER NOT NULL,
                          module_id INTEGER NOT NULL,
                          assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                          FOREIGN KEY (lecturer_id) REFERENCES lecturers (id),
                          FOREIGN KEY (module_id) REFERENCES modules (id),
                          UNIQUE(lecturer_id, module_id))''')
            print("Created lecturer_modules table")
        
        # Create indexes if they don't exist
        c.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_attendance_student_session'")
        if not c.fetchone():
            c.execute('CREATE INDEX idx_attendance_student_session ON attendance (student_id, session_id)')
            print("Created index idx_attendance_student_session")
        
        c.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_student_modules_student'")
        if not c.fetchone():
            c.execute('CREATE INDEX idx_student_modules_student ON student_modules (student_id)')
            print("Created index idx_student_modules_student")
        
        c.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_student_modules_module'")
        if not c.fetchone():
            c.execute('CREATE INDEX idx_student_modules_module ON student_modules (module_id)')
            print("Created index idx_student_modules_module")
        
        c.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_lecturer_modules_lecturer'")
        if not c.fetchone():
            c.execute('CREATE INDEX idx_lecturer_modules_lecturer ON lecturer_modules (lecturer_id)')
            print("Created index idx_lecturer_modules_lecturer")
        
        c.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_lecturer_modules_module'")
        if not c.fetchone():
            c.execute('CREATE INDEX idx_lecturer_modules_module ON lecturer_modules (module_id)')
            print("Created index idx_lecturer_modules_module")
        
        conn.commit()
    except Exception as e:
        print(f"Error updating database: {e}")
        conn.rollback()
    finally:
        conn.close()

def create_predefined_modules():
    """Create predefined modules if they don't exist"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    predefined_modules = [
        ('Machine Intelligence', 'MCHI', 'Accounting and Informatics'),
        ('Business Intelligence', 'BI', 'Accounting and Informatics'),
        ('Project Management', 'PRMN', 'Management Sciences'),
        ('Graphic Design', 'GRPH', 'Arts and Design'),
        ('Software Engineering', 'SFEN', 'Engineering and the Built Environment'),
        ('Final Project', 'PRJT', 'Applied Sciences')
    ]
    
    try:
        for name, code, faculty in predefined_modules:
            # Check if module already exists
            c.execute('SELECT id FROM modules WHERE code = ?', (code,))
            if not c.fetchone():
                # Use lecturer_id 1 as default (create a default lecturer if needed)
                c.execute('INSERT OR IGNORE INTO lecturers (id, name, surname, email, Faculty, password) VALUES (?, ?, ?, ?, ?, ?)',
                         (1, 'Default', 'Lecturer', 'default@dut.ac.za', 'Accounting and Informatics', hash_password('default123')))
                
                c.execute('INSERT OR IGNORE INTO modules (name, code, Faculty, lecturer_id) VALUES (?, ?, ?, ?)',
                         (name, code, faculty, 1))
        
        conn.commit()
        print("Predefined modules checked/created successfully!")
        
    except Exception as e:
        print(f"Error creating predefined modules: {e}")
        conn.rollback()
    
    finally:
        conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

if __name__ == '__main__':
    init_db()
    update_db()
    create_predefined_modules()
    print("Database initialized, updated, and predefined modules created successfully!")