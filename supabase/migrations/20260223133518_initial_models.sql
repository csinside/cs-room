-- 1. Create independent tables first
CREATE TABLE users (
    email VARCHAR(100) PRIMARY KEY,
    uid VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    cmu_email VARCHAR(100) UNIQUE,
    role VARCHAR NOT NULL
);
CREATE INDEX ix_users_uid ON users(uid);

CREATE TABLE rooms_data (
    room_name VARCHAR PRIMARY KEY,
    capacity INTEGER NOT NULL,
    type VARCHAR NOT NULL,
    description VARCHAR NOT NULL
);
CREATE INDEX ix_rooms_data_room_name ON rooms_data(room_name);

-- 2. Create dependent tables
CREATE TABLE room_images (
    id SERIAL PRIMARY KEY,
    room_name VARCHAR NOT NULL REFERENCES rooms_data(room_name) ON DELETE CASCADE,
    image_name VARCHAR NOT NULL,
    image_url VARCHAR NOT NULL
);
CREATE INDEX ix_room_images_id ON room_images(id);

CREATE TABLE request_data (
    request_id SERIAL PRIMARY KEY,
    request_by VARCHAR(100) NOT NULL REFERENCES users(email),
    request_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_multiple_request BOOLEAN NOT NULL DEFAULT FALSE,
    multiple_request_details JSONB NOT NULL DEFAULT '{}'::jsonb,
    title VARCHAR NOT NULL,
    propose VARCHAR NOT NULL,
    room_name VARCHAR NOT NULL REFERENCES rooms_data(room_name),
    date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    professor_approved VARCHAR NOT NULL,
    admin_approved VARCHAR NOT NULL,
    rejected_reason VARCHAR NOT NULL
);
CREATE INDEX ix_request_data_request_id ON request_data(request_id);
CREATE INDEX ix_request_data_room_name ON request_data(room_name);

CREATE TABLE reserved_data (
    id SERIAL PRIMARY KEY,
    reserved_id INTEGER NOT NULL REFERENCES request_data(request_id) ON DELETE CASCADE,
    owner VARCHAR(100) NOT NULL REFERENCES users(email),
    date DATE NOT NULL,
    room_name VARCHAR NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    propose VARCHAR NOT NULL,
    title VARCHAR NOT NULL
);
CREATE INDEX ix_reserved_data_id ON reserved_data(id);