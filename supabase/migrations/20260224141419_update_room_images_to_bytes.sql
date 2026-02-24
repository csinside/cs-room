ALTER TABLE room_images 
DROP COLUMN image_url,
ADD COLUMN image_data BYTEA NOT NULL;