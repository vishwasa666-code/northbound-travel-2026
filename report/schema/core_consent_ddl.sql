BEGIN;
--
-- Add field terms_accepted_at to userprofile
--
ALTER TABLE "core_userprofile" ADD COLUMN "terms_accepted_at" timestamp with time zone NULL;
COMMIT;
