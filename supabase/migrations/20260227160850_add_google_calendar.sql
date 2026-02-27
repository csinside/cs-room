-- Ensure rooms_data can store the Google Calendar link
ALTER TABLE rooms_data 
ADD COLUMN IF NOT EXISTS google_calendar_id VARCHAR(255);

-- Ensure reserved_data can store Google Event metadata
ALTER TABLE reserved_data 
ADD COLUMN IF NOT EXISTS google_event_id VARCHAR(255),
ADD COLUMN IF NOT EXISTS google_event_link TEXT;

-- Update reserved_data to CASCADE when a request is deleted
ALTER TABLE reserved_data 
DROP CONSTRAINT IF EXISTS reserved_data_reserved_id_fkey;

ALTER TABLE reserved_data 
ADD CONSTRAINT reserved_data_reserved_id_fkey 
FOREIGN KEY (reserved_id) 
REFERENCES request_data(request_id) 
ON DELETE CASCADE;