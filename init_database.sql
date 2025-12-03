-- Initialize the TV Shows database with schema and sample data
-- This creates the tv_shows table and loads 25 doctor-themed TV shows

-- Create the main table
CREATE TABLE IF NOT EXISTS tv_shows (
    id SERIAL PRIMARY KEY,
    show_name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert 25 doctor-themed TV shows
INSERT INTO tv_shows (show_name, description) VALUES
('Grey''s Anatomy', 'A medical drama following the personal and professional lives of the physicians and staff of Grey Sloan Memorial Hospital.'),
('ER', 'A fast-paced medical drama depicting the daily operations, professional relationships, and personal crises of the staff at Cook County General Hospital.'),
('House M.D.', 'Follows the brilliant but eccentric diagnostician Dr. Gregory House and his team as they solve complex medical mysteries.'),
('The Good Doctor', 'A young surgeon with autism and savant syndrome navigates his career and relationships at a prestigious hospital.'),
('The Resident', 'Follows the medical team at Chastain Park Memorial Hospital as they navigate the business side of healthcare and complex cases.'),
('Scrubs', 'A comedy-drama set in a teaching hospital, following the lives and careers of several residents and attending physicians.'),
('Doogie Howser, M.D.', 'A teenage prodigy becomes a licensed physician and must balance his medical career with his personal life and family.'),
('Chicago Med', 'Follows the emergency department physicians and staff at Northwestern Memorial Hospital in Chicago.'),
('The Resident', 'Explores the unique relationships between physicians and staff at a leading teaching hospital.'),
('St. Elsewhere', 'A groundbreaking medical drama set in the basement of a teaching hospital, exploring patient cases and staff relationships.'),
('Private Practice', 'A spin-off of Grey''s Anatomy following physicians in a private medical practice in Los Angeles.'),
('Code Black', 'Focuses on the emergency medicine department of Angels Memorial Hospital and the physicians fighting daily for their patients.'),
('Doc Martin', 'A British comedy-drama following Dr. Martin Ellingham, a retired neurosurgeon who moves to a small coastal village in Devon and becomes the local doctor.'),
('The Knick', 'Set in a hospital in 1900s New York, follows the surgeons and staff navigating groundbreaking medical procedures and personal conflicts.'),
('M*A*S*H', 'A dark comedy set in a mobile army surgical hospital during the Korean War, blending humor with the realities of military medicine.'),
('Northern Exposure', 'A quirky comedy-drama featuring a New York psychiatrist working in a small Alaskan town to repay his medical school loans.'),
('Boston Medical', 'A reality series documenting the cases and personal stories of physicians at Boston Medical Center.'),
('Royal Pains', 'A physician moves to the Hamptons and begins practicing private concierge medicine for wealthy patients.'),
('Nurses', 'A medical drama centered on the lives and work of nurses in a busy urban hospital.'),
('The Mindy Project', 'A comedy following an obstetrician-gynecologist in New York City as she navigates her career and personal relationships.'),
('Diagnosis: Murder', 'A comedy-mystery series featuring a hospital physician who solves crimes in his spare time.'),
('Medical Police', 'An action-comedy series featuring physicians who work as undercover operatives for the government.'),
('Emily Owens, M.D.', 'A young physician returns to her hometown and must navigate her medical career while reconnecting with her past.'),
('Under the Dome', 'While not primarily medical, features a physician as a central character in a sci-fi drama set in an isolated town.'),
('New Amsterdam', 'Follows the medical director of the oldest public hospital in America as he implements changes and helps patients.');

-- Verify the data was loaded
SELECT COUNT(*) as total_shows FROM tv_shows;
