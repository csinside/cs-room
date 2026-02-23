-- 1. Drop the existing foreign key constraint
ALTER TABLE reserved_data 
DROP CONSTRAINT reserved_data_owner_fkey;

-- 2. Add the new foreign key pointing to cmu_email
ALTER TABLE reserved_data 
ADD CONSTRAINT reserved_data_owner_fkey 
FOREIGN KEY (owner) REFERENCES users(cmu_email);