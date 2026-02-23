-- 1. Drop the existing foreign key constraint
ALTER TABLE request_data 
DROP CONSTRAINT request_data_request_by_fkey;

-- 2. Add the new foreign key pointing to cmu_email
ALTER TABLE request_data 
ADD CONSTRAINT request_data_request_by_fkey 
FOREIGN KEY (request_by) REFERENCES users(cmu_email);