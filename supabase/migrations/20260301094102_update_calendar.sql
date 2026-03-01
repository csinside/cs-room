-- 1. Add the missing calendar ID to the users table
ALTER TABLE public.users 
ADD COLUMN IF NOT EXISTS google_calendar_id character varying;

-- 2. Clean up reserved_data (moved these to events_data)
ALTER TABLE public.reserved_data 
DROP COLUMN IF EXISTS google_event_id,
DROP COLUMN IF EXISTS google_event_link;

-- Update reserved_data foreign key to include CASCADE
ALTER TABLE public.reserved_data DROP CONSTRAINT IF EXISTS reserved_data_reserved_id_fkey;
ALTER TABLE public.reserved_data
ADD CONSTRAINT reserved_data_reserved_id_fkey 
FOREIGN KEY (reserved_id) REFERENCES public.request_data(request_id) ON DELETE CASCADE;

-- 3. Update events_data schema
ALTER TABLE public.events_data 
DROP COLUMN IF EXISTS is_master_sync;

ALTER TABLE public.events_data 
ADD COLUMN IF NOT EXISTS room_name character varying;

-- Update events_data foreign keys (Targeting request_data now, and adding room_name)
ALTER TABLE public.events_data DROP CONSTRAINT IF EXISTS events_data_reserved_id_fkey;

ALTER TABLE public.events_data
ADD CONSTRAINT events_data_room_name_fkey 
FOREIGN KEY (room_name) REFERENCES public.rooms_data(room_name) ON DELETE CASCADE,
ADD CONSTRAINT events_data_reserved_id_fkey 
FOREIGN KEY (reserved_id) REFERENCES public.request_data(request_id) ON DELETE CASCADE;