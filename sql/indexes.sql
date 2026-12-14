CREATE INDEX IF NOT EXISTS idx_students_room_birthday
    ON Students(room, birthday);

CREATE INDEX IF NOT EXISTS idx_students_room_inc_sex
    ON Students(room) INCLUDE (sex);
