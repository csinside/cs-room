-- Remove the old constraint
ALTER TABLE room_images 
DROP CONSTRAINT IF EXISTS room_images_room_name_fkey;

-- Add the new constraint with CASCADE
ALTER TABLE room_images 
ADD CONSTRAINT room_images_room_name_fkey 
FOREIGN KEY (room_name) 
REFERENCES rooms_data(room_name) 
ON DELETE CASCADE;