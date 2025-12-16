-- USERS TABLE
CREATE TABLE USERS (
    uid VARCHAR(28) PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    user_type VARCHAR(10) NOT NULL,
    accept_feedback_email BOOLEAN NOT NULL DEFAULT FALSE,
    subscription_tier VARCHAR(10) NOT NULL,
    free_trial_used BOOLEAN NOT NULL DEFAULT FALSE,
    subscription_end_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

------------------------------------------------------------

-- KIDS TABLE
CREATE TABLE KIDS (
    id VARCHAR(20) PRIMARY KEY,
    parent_id VARCHAR(28) NOT NULL,
    kid_name VARCHAR(100) NOT NULL,
    kid_birth_date DATE NOT NULL,
    videos_since_last_report INT NOT NULL DEFAULT 0,
    gender VARCHAR(10),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_kids_parent FOREIGN KEY (parent_id)
        REFERENCES USERS(uid) ON DELETE CASCADE
);

------------------------------------------------------------

-- TALES TABLE
CREATE TABLE TALES (
    id VARCHAR(20) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(50) NOT NULL,
    canonical_moral TEXT NOT NULL,
    age_recommendation VARCHAR(10),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

------------------------------------------------------------

-- STORY_SESSIONS TABLE
CREATE TABLE STORY_SESSIONS (
    id VARCHAR(20) PRIMARY KEY,
    user_id VARCHAR(28) NOT NULL,
    kid_id VARCHAR(20) NOT NULL,
    tale_id VARCHAR(20) NOT NULL,
    selected_style VARCHAR(50) NOT NULL,
    session_status VARCHAR(20) NOT NULL,
    current_act INT NOT NULL,
    analysis_status VARCHAR(20) NOT NULL,
    video_generated BOOLEAN NOT NULL DEFAULT FALSE,
    video_generation_status VARCHAR(20),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES USERS(uid),
    CONSTRAINT fk_sessions_kid FOREIGN KEY (kid_id) REFERENCES KIDS(id),
    CONSTRAINT fk_sessions_tale FOREIGN KEY (tale_id) REFERENCES TALES(id)
);

------------------------------------------------------------

-- FINAL_VIDEOS TABLE
CREATE TABLE FINAL_VIDEOS (
    id VARCHAR(20) PRIMARY KEY,
    session_id VARCHAR(20) NOT NULL UNIQUE,
    duration_seconds FLOAT NOT NULL,
    resolution VARCHAR(20) NOT NULL,
    has_watermark BOOLEAN NOT NULL,
    is_free_video BOOLEAN NOT NULL,
    user_subscription_tier VARCHAR(10) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    view_count INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_final_video_session FOREIGN KEY (session_id)
        REFERENCES STORY_SESSIONS(id)
);

------------------------------------------------------------

-- USER_CREATED_VIDEOS TABLE
CREATE TABLE USER_CREATED_VIDEOS (
    id VARCHAR(20) PRIMARY KEY,
    final_video_id VARCHAR(20) NOT NULL UNIQUE,
    is_public BOOLEAN NOT NULL DEFAULT FALSE,
    share_code VARCHAR(20) UNIQUE,
    selected_title VARCHAR(255) NOT NULL,
    selected_tags VARCHAR(255) NOT NULL,
    like_count INT NOT NULL DEFAULT 0,
    comment_count INT NOT NULL DEFAULT 0,
    is_featured BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_user_created_final FOREIGN KEY (final_video_id)
        REFERENCES FINAL_VIDEOS(id)
);
