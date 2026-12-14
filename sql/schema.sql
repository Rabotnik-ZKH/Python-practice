CREATE TABLE IF NOT EXISTS Rooms(
    roomId int primary key,
    name varchar(50) not null
);

CREATE TABLE IF NOT EXISTS Students(
    studentId int primary key,
    name varchar(100) not null,
    birthday date not null,
    sex char(1) not null check (sex IN ('M', 'F')),
    room int not null,
    Constraint fk_students_room
    Foreign key (room)
    References Rooms(roomId)
    On delete cascade
);

CREATE INDEX IF NOT EXISTS idx_students_room_birthday
    ON Students(room, birthday);

CREATE INDEX IF NOT EXISTS idx_students_room_inc_sex
    ON Students(room) INCLUDE (sex);

