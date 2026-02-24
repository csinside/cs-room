ALTER TABLE room_images 
ADD COLUMN content_type VARCHAR NOT NULL DEFAULT 'image/jpeg';

ALTER TABLE room_images 
ALTER COLUMN content_type DROP DEFAULT;