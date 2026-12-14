DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS rooms;

CREATE TABLE rooms(
    room_id int primary key,
    name varchar(50) not null
);

CREATE TABLE students(
    student_id int primary key,
    name varchar(100) not null,
    birthday date not null,
    sex char(1) not null check (sex IN ('M', 'F')),
    room_id int not null,
    Constraint fk_students_room
    Foreign key (room_id)
    References rooms(room_id)
    On delete cascade
);
