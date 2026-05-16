# stage 1 - Notification System API Design

Core Features:
- Create notification
- Fetch notification
- mark notification as read
- delete notification
- Real time notification

base url:
http://127.0.0.1:8000/api/v1

1.Authorization : Bearer token
2.content-type : application/json

1. create notification 

Post - http://127.0.0.1:8000/api/v1/notification/

Request:
{
  "StudentID":[1,2],
  "type":"placement",
  "message": "Amazon Hiring"
}

Response :
{
  "Success": true,
  "message": "Notification created successfully"
}

2. Fetch notification

Get - http://127.0.0.1:8000/api/v1/students/{studentID}/notification/

3. Fetch single notification

Get - http://127.0.0.1:8000/api/v1/notification/{notificationID}/

4. Mark as read

patch - http://127.0.0.1:8000/api/v1/notification/{notificationID}/read/


REAL TIME NOTIFICATION
Mechanism: websockets

endpoint ws://localhost:8000/ws/notification/{studentId}


Logging

custom loggin middleware will log:
-api endpoint
-http method
-response status


# stage 2 - Database selection
1. student table schema
CREATE TABLE students (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(150) UNIQUE,
    department VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

2. notifccation table schema
CREATE TABLE notifications (
    id UUID PRIMARY KEY,
    student_id BIGINT REFERENCES students(id),
    notification_type VARCHAR(20),
    message TEXT,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

problems 
- slow queries
- high DB load
- storage increase

solutions: indexing, pagination

# stage 3 - Query

SELECT * FROM notifications wheere studentid = 1 and is_read = false order by  created_at desc;

optimizatin - create composite index

CREATE INDEX idx_notifications_student_id_is_read ON notifications (student_id, is_read, created_at DESC);

should every column be indexed?
no too many indexex slow inserts and updates

# stage 4

solutions
1.  pagination load notification in smaller chunks
2. push notifications in real time instead of polling(websockets)
3. load notification only when need(Lazy loading)

# stage 5

problems
1. sequential process  - notification sent by one by one 
                       - very slow
2. no retry machine - failed emails are lost
3. tigh coupling - DB save, email, and push notifications depend on each other
4. no fault tolerance - failed jobs can't recover

solutions:
- worker service, retry machines

workflow
1. HR clicks Notify All
2. Request added to queue
3. Workers process notifications asynchronously
4. Save notification to DB first
5. Send email separately
6. Push notification separately
7. Retry failed jobs

pseudocode:
def notificationall(studentid, message):
      queue,publish(job)

def worker(job):
      savae_to_db()
      send_email()
      push_notification()