CREATE INDEX IF NOT EXISTS idx_students_room_birthday
    ON students(room_id, birthday);

CREATE INDEX IF NOT EXISTS idx_students_room_inc_sex
    ON students(room_id) INCLUDE (sex);
