-- 1. Create independent tables first

CREATE TABLE public.users (
    email character varying(100) NOT NULL,
    uid character varying UNIQUE,
    hashed_password character varying NOT NULL,
    cmu_email character varying(100) UNIQUE,
    role character varying NOT NULL,
    google_calendar_id character varying,
    CONSTRAINT users_pkey PRIMARY KEY (email)
);
CREATE INDEX ix_users_uid ON public.users(uid);

CREATE TABLE public.rooms_data (
    room_name character varying NOT NULL,
    capacity integer NOT NULL,
    type character varying NOT NULL,
    description character varying NOT NULL,
    google_calendar_id character varying,
    CONSTRAINT rooms_data_pkey PRIMARY KEY (room_name)
);
CREATE INDEX ix_rooms_data_room_name ON public.rooms_data(room_name);


-- 2. Create tables with dependencies

CREATE TABLE public.request_data (
    request_id serial NOT NULL,
    request_by character varying NOT NULL,
    request_at timestamp with time zone NOT NULL DEFAULT now(),
    is_multiple_request boolean NOT NULL DEFAULT false,
    multiple_request_details jsonb NOT NULL DEFAULT '{}'::jsonb,
    title character varying NOT NULL,
    propose character varying NOT NULL,
    room_name character varying NOT NULL,
    date date NOT NULL,
    start_time time without time zone NOT NULL,
    end_time time without time zone NOT NULL,
    professor_approved character varying NOT NULL,
    admin_approved character varying NOT NULL,
    rejected_reason character varying NOT NULL,
    to_professor character varying NOT NULL,
    CONSTRAINT request_data_pkey PRIMARY KEY (request_id),
    CONSTRAINT request_data_room_name_fkey FOREIGN KEY (room_name) REFERENCES public.rooms_data(room_name),
    CONSTRAINT request_data_request_by_fkey FOREIGN KEY (request_by) REFERENCES public.users(cmu_email)
);
CREATE INDEX ix_request_data_request_id ON public.request_data(request_id);
CREATE INDEX ix_request_data_room_name ON public.request_data(room_name);

CREATE TABLE public.reserved_data (
    id serial NOT NULL,
    reserved_id integer NOT NULL,
    owner character varying NOT NULL,
    date date NOT NULL,
    room_name character varying NOT NULL,
    start_time time without time zone NOT NULL,
    end_time time without time zone NOT NULL,
    propose character varying NOT NULL,
    title character varying NOT NULL,
    CONSTRAINT reserved_data_pkey PRIMARY KEY (id),
    CONSTRAINT reserved_data_owner_fkey FOREIGN KEY (owner) REFERENCES public.users(cmu_email),
    CONSTRAINT reserved_data_reserved_id_fkey FOREIGN KEY (reserved_id) REFERENCES public.request_data(request_id) ON DELETE CASCADE
);
CREATE INDEX ix_reserved_data_id ON public.reserved_data(id);

CREATE TABLE public.room_images (
    id serial NOT NULL,
    room_name character varying NOT NULL,
    image_name character varying NOT NULL,
    image_data bytea,
    content_type character varying NOT NULL,
    image_url character varying,
    CONSTRAINT room_images_pkey PRIMARY KEY (id),
    CONSTRAINT room_images_room_name_fkey FOREIGN KEY (room_name) REFERENCES public.rooms_data(room_name) ON DELETE CASCADE ON UPDATE CASCADE
);
CREATE INDEX ix_room_images_id ON public.room_images(id);

CREATE TABLE public.events_data (
    id serial NOT NULL,
    reserved_id integer NOT NULL,
    room_name character varying NOT NULL,
    google_event_id character varying NOT NULL UNIQUE,
    is_user_sync boolean NOT NULL,
    is_room_sync boolean NOT NULL,
    CONSTRAINT events_data_pkey PRIMARY KEY (id),
    CONSTRAINT events_data_reserved_id_fkey FOREIGN KEY (reserved_id) REFERENCES public.request_data(request_id) ON DELETE CASCADE,
    CONSTRAINT events_data_room_name_fkey FOREIGN KEY (room_name) REFERENCES public.rooms_data(room_name) ON DELETE CASCADE ON UPDATE CASCADE
);