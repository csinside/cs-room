-- Remove the redundant google_calendar_id column from events_data
ALTER TABLE public.events_data 
DROP COLUMN IF EXISTS google_calendar_id;