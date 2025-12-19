import streamlit as st
import pandas as pd
import database as db
import datetime

def safe_rerun():
    '''
    Safely rerun the Streamlit app if possible.
    :return: None
    '''
    try:
        # use experimental_rerun if available
        if hasattr(st, "experimental_rerun"):
            # call the rerun function
            st.experimental_rerun()
    except Exception:
        # fallback: set a flag in session state that UI can use
        st.session_state._rerun_requested = True

def main():
    st.title("Sound Wave Band Company Management")

    # main menu
    menu = ["Create tables", "Drop tables", "Insert data", "Show data", "Report 1", "Report 2", "Report 3", "Report 4", "Report 5", "Report 6", "Report 7", "Report 8", "Bands", "Band Update", "Musicians", "Skills", "Events", "Delete Event", "Performances"]
    # show menu as a visible list instead of a dropdown
    choice = st.sidebar.radio("Menu", menu)

    if choice == "Report 1":
        # Report 1: Band performance summary
        st.subheader("Report 1 — Band performance summary")
        st.write("This report shows average rating, total performance revenue and number of performances per band, ordered by rating then revenue.")
        sql = '''
            SELECT b.band_id,
                   b.band_name,
                   ROUND(AVG(p.rating), 2) AS avg_rating,
                   ROUND(COALESCE(SUM(p.revenue),0), 2) AS total_revenue,
                   COUNT(p.performance_id) AS num_performances,
                    COALESCE(SUM(p.attendance), 0) AS total_attendance
            FROM bands AS b
            LEFT JOIN performances AS p ON p.band_id = b.band_id
            GROUP BY b.band_id, b.band_name
            ORDER BY avg_rating DESC, total_revenue DESC;
        '''
        try:
            # Execute the report query (assumes `performances` table exists with columns rating,revenue,performance_id)
            report_data = db.fetch_query(sql)
            # display results
            if not report_data:
                st.info("No data returned for Report 1.")
            else:
                # build DataFrame for display
                df = pd.DataFrame(report_data, columns=["Band ID", "Band", "Average Rating", "Total Revenue", "Performances", "Total Attendance"])
                st.dataframe(df)
                st.write(f"Total bands: {len(df)}")
                # provide CSV download
                csv = df.to_csv(index=False)
                st.download_button("Download Report 1 as CSV", data=csv, file_name="report1_bands.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 1: {e}")
        return

    if choice == "Report 2":
        # Report 2: Bands in a specific city
        st.subheader("Report 2 — Bands in a specific city")
        st.write('This report lists bands that are based in the selected city (joined with the cities table).')
        # populate city selectbox from the cities table so user can choose instead of hard-coding
        try:
            city_rows = db.fetch_query("SELECT DISTINCT city_name FROM cities ORDER BY city_name")
            city_options = [r[0] for r in city_rows] if city_rows else []
        except Exception as e:
            # Throw error message
            st.error(f"Could not load cities: {e}")
            return

        # check if any cities are available
        if not city_options:
            # no cities found
            st.info("No cities available. Insert cities first.")
            return

        # choose a default - prefer London if present
        default_index = city_options.index("London") if "London" in city_options else 0
        # city selectbox
        city_name = st.selectbox("Select city", options=city_options, index=default_index)

        # Report 2 query
        sql = '''
            SELECT c.city_name, c.population, b.*
            FROM bands AS b
            INNER JOIN cities AS c ON b.city_id = c.city_id
            WHERE c.city_name = ?;
        '''
        try:
            # Execute the report query
            rows = db.fetch_query(sql, (city_name,))
            if not rows:
                # no data found
                st.info(f"No bands found for city: {city_name}")
            else:
                # build column names from bands table info and prepend City and Population
                cols_info = db.fetch_query('PRAGMA table_info("bands")')
                band_cols = [c[1] for c in cols_info]
                columns = ["City", "Population"] + band_cols
                # build DataFrame for display
                df = pd.DataFrame(rows, columns=columns)
                st.dataframe(df)
                st.write(f"Rows: {len(df)} — Columns: {len(columns)}")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 2: {e}")
        return

    if choice == "Report 3":
        # Report 3: Sum of performance revenue per band for a year
        st.subheader("Report 3 — Sum of performance revenue per band for a year")
        st.write('This report computes total performance revenue per band for the selected year.')
        year = st.number_input("Year for Report 3", min_value=2000, max_value=2100, value=2025, key="report3_year")

        # Report 3 query
        sql = '''
            SELECT b.band_name AS BandName,
                   SUM(p.revenue) AS SumOfPerformanceRevenue
            FROM events AS e
            INNER JOIN performances AS p ON e.event_id = p.event_id
            INNER JOIN bands AS b ON b.band_id = p.band_id
            WHERE strftime('%Y', e.event_date) = ?
            GROUP BY b.band_name
            ORDER BY SumOfPerformanceRevenue DESC;
        '''
        try:
            # Execute the report query
            rows = db.fetch_query(sql, (str(year),))
            if not rows:
                # no data found
                st.info(f"No performance revenue found for year {year}.")
            else:
                # build DataFrame for display
                df = pd.DataFrame(rows, columns=["Band", "SumOfPerformanceRevenue"])
                df["SumOfPerformanceRevenue"] = df["SumOfPerformanceRevenue"].astype(float).map(lambda x: round(x, 2))
                st.dataframe(df)
                st.write(f"Rows: {len(df)}")
                csv = df.to_csv(index=False)
                st.download_button("Download Report 3 as CSV", data=csv, file_name=f"report3_{year}.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 3: {e}")
        return

    if choice == "Report 4":
        # Report 4: Event revenue vs performances
        st.subheader("Report 4 — Event revenue vs performances")
        st.write('Shows per-event total revenue from performances.')

        # Report 4 query
        sql = '''
            SELECT e.event_id,
                   e.event_name,
                   DATE(replace(e.event_date, 'T', ' ')) AS event_date,
                   ROUND(COALESCE(SUM(p.revenue), 0), 2) AS event_total_revenue_from_performances
            FROM events AS e
            LEFT JOIN performances AS p ON p.event_id = e.event_id
            GROUP BY e.event_id, e.event_name, e.event_date
            ORDER BY event_total_revenue_from_performances DESC;
        '''

        try:
            # Execute the report query
            rows = db.fetch_query(sql)
            if not rows:
                st.info("No events or performance revenue found.")
                return

            # build DataFrame for display
            df = pd.DataFrame(rows, columns=["Event ID", "Event Name", "Event Date", "Event Total Revenue From Performances"])
            # ensure numeric formatting
            df["Event Total Revenue From Performances"] = df["Event Total Revenue From Performances"].astype(float).map(lambda x: round(x, 2))
            # display results
            st.dataframe(df)
            csv = df.to_csv(index=False)
            st.download_button("Download Report 4 as CSV", data=csv, file_name="report4_events.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 4: {e}")
        return

    if choice == "Report 5":
        # Report 5: Musicians by selected skill
        st.subheader("Report 5 — Musicians by selected skill")
        st.write("Select a musical skill to list all musicians who have that skill along with their band.")

        # load skills for the dropdown
        try:
            # fetch skill names
            skills_rows = db.fetch_query("SELECT skill_name FROM skills ORDER BY skill_name")
            skill_options = [r[0] for r in skills_rows] if skills_rows else []
        except Exception as e:
            # Throw error message
            st.error(f"Could not load skills: {e}")
            return

        if not skill_options:
            # no skills found
            st.info("No skills available. Insert skills first.")
            return

        # default to Guitar if available
        default_index = skill_options.index("Guitar") if "Guitar" in skill_options else 0
        selected_skill = st.selectbox("Select skill", options=skill_options, index=default_index)

        # Report 5 query
        sql = '''
            SELECT m.musician_id,
                   m.musician_name,
                   COALESCE(m.musician_last_name, '') AS musician_last_name,
                   COALESCE(m.musician_age, '') AS musician_age,
                   b.band_name
            FROM musicians AS m
            JOIN musician_skills AS ms ON m.musician_id = ms.musician_id
            JOIN skills AS s ON ms.skill_id = s.skill_id
            LEFT JOIN bands AS b ON m.band_id = b.band_id
            WHERE s.skill_name = ?
            ORDER BY m.musician_name;
        '''
        try:
            # Execute the report query
            rows = db.fetch_query(sql, (selected_skill,))
            if not rows:
                st.info(f"No musicians found with the skill: {selected_skill}")
            else:
                # build DataFrame for display
                df = pd.DataFrame(rows, columns=["Musician ID", "First Name", "Last Name", "Age", "Band"])
                st.dataframe(df)
                csv = df.to_csv(index=False)
                st.download_button(f"Download Report 5 ({selected_skill}) as CSV", data=csv, file_name=f"report5_{selected_skill}.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 5: {e}")
        return

    if choice == "Report 6":
        # Report 6: Band managers and contact details
        st.subheader("Report 6 — Band managers and contact details")
        st.write("Lists musicians who are marked as band managers along with their band's contact email and phone.")

        # Report 6 query
        sql = '''
            SELECT m.musician_id,
                   m.musician_name,
                   m.musician_last_name,
                   m.musician_age,
                   b.band_name,
                   b.contact_email,
                   b.contact_phone
            FROM musicians AS m
            JOIN bands AS b ON m.band_id = b.band_id
            WHERE m.is_band_manager = 1
            ORDER BY m.musician_name;
        '''
        try:
            # Execute the report query
            rows = db.fetch_query(sql)
            if not rows:
                st.info("No band managers found in the database.")
            else:
                # build DataFrame for display
                df = pd.DataFrame(rows, columns=["Musician ID", "First Name", "Last Name", "Age", "Band", "Contact Email", "Contact Phone"])
                st.dataframe(df)
                csv = df.to_csv(index=False)
                st.download_button("Download Report 6 as CSV", data=csv, file_name="report6_band_managers.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 6: {e}")
        return

    if choice == "Report 7":
        # Report 7: Musicians and their skills per band
        st.subheader("Report 7 — Musicians and skills per band")
        st.write("This report lists musicians and their skills for a selected band.")
        st.write("Purpose: list each musician in a band and the musical skills they have (comma-separated). Useful to audit team coverage and identify missing skills.")
        st.write("Select a band (or 'All') to list each musician and a comma-separated list of their skills.")

        # load bands for selection
        try:
            # fetch band ids and names
            bands_rows = db.fetch_query("SELECT band_id, band_name FROM bands ORDER BY band_name")
            band_options = [("All", None)] + [(r[1], r[0]) for r in bands_rows]
            band_display = [b[0] for b in band_options]
        except Exception as e:
            # Throw error message
            st.error(f"Could not load bands: {e}")
            return

        if not band_options:
            # no bands found
            st.info("No bands available. Insert bands first.")
            return


        default_idx = 0
        # default to first band if available
        selected_display = st.selectbox("Select band", options=band_display, index=default_idx)
        selected_band_id = next((b[1] for b in band_options if b[0] == selected_display), None)

        # Query: group musician skills into a comma-separated list using GROUP_CONCAT
        base_sql = '''
            SELECT b.band_id,
                   b.band_name,
                   m.musician_id,
                   m.musician_name,
                   COALESCE(GROUP_CONCAT(s.skill_name, ', '), '') AS skills
            FROM musicians m
            LEFT JOIN bands b ON m.band_id = b.band_id
            LEFT JOIN musician_skills ms ON ms.musician_id = m.musician_id
            LEFT JOIN skills s ON s.skill_id = ms.skill_id
            {where_clause}
            GROUP BY b.band_id, m.musician_id
            ORDER BY b.band_name, m.musician_name;
        '''

        try:
            # Execute the report query with or without band filter
            if selected_band_id is None:
                rows = db.fetch_query(base_sql.format(where_clause=""))
            else:
                rows = db.fetch_query(base_sql.format(where_clause="WHERE b.band_id = ?"), (selected_band_id,))

            if not rows:
                # no data found
                st.info("No musicians found for the selected band.")
                return

            # build DataFrame for display
            df = pd.DataFrame(rows, columns=["Band ID", "Band", "Musician ID", "Musician", "Skills"])
            st.dataframe(df)
            st.download_button(f"Download Report 7 ({selected_display}) as CSV", data=df.to_csv(index=False), file_name=f"report7_musicians_by_band_{selected_display}.csv", mime="text/csv")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 7: {e}")
        return

    if choice == "Report 8":
        # Report 8: Events performance summary
        st.subheader("Report 8 — Events performance summary")
        st.write("This report for each event shows a per-event summary including date, location, number of bands, total revenue, average rating, and attendance.")

        # populate year dropdown from events table (distinct years)
        try:
            # fetch distinct years from event_date
            year_rows = db.fetch_query("SELECT DISTINCT strftime('%Y', event_date) FROM events WHERE event_date IS NOT NULL ORDER BY 1 DESC")
            year_options = [r[0] for r in year_rows if r[0]]
        except Exception:
            year_options = []

        if not year_options:
            # fallback: current year
            year_options = [str(datetime.datetime.now().year)]

        year_options = ["All"] + year_options
        # default to the most recent year if available
        default_idx = 1 if len(year_options) > 1 else 0
        selected_year = st.selectbox("Select year", options=year_options, index=default_idx)

        try:
            # build WHERE clause depending on selection
            if selected_year == "All":
                where_clause = ""
                params = None
            else:
                where_clause = "WHERE strftime('%Y', e.event_date) = ?"
                params = (selected_year,)

            # Per-event summary only; we include optional year filter via {where_clause}
            sql_sum = '''
                SELECT e.event_id,
                       e.event_name,
                       DATE(replace(e.event_date, 'T', ' ')) AS event_date,
                       el.event_location_name AS location,
                       COUNT(DISTINCT p.band_id) AS num_bands,
                       ROUND(COALESCE(SUM(p.revenue),0),2) AS total_revenue,
                       ROUND(AVG(p.rating),2) AS avg_rating,
                       COALESCE(SUM(p.attendance),0) AS total_attendance
                FROM events e
                LEFT JOIN performances p ON p.event_id = e.event_id
                LEFT JOIN event_location el ON e.event_location_id = el.event_location_id
                {where_clause}
                GROUP BY e.event_id, e.event_name, e.event_date, el.event_location_name
                ORDER BY total_revenue DESC;
            '''
            cols = ["Event ID","Event Name","Event Date","Location","Num Bands","Total Revenue","Average Rating","Total Attendance"]

            if params:
                # execute with year filter
                rows = db.fetch_query(sql_sum.format(where_clause=where_clause), params)
            else:
                # execute without year filter
                rows = db.fetch_query(sql_sum.format(where_clause=""))

            if not rows:
                # no data found
                st.info("No events or performance data found for the selected year.")
                return

            # build DataFrame for display
            df = pd.DataFrame(rows, columns=cols)
            # format numeric columns
            df["Total Revenue"] = df["Total Revenue"].astype(float).map(lambda x: round(x,2))
            df["Average Rating"] = df["Average Rating"].apply(lambda v: round(v,2) if v is not None else None)
            st.dataframe(df)
            st.download_button("Download Report 8 (Summary) as CSV", data=df.to_csv(index=False), file_name=f"report8_event_summary_{selected_year}.csv", mime="text/csv")

        except Exception as e:
            # Throw error message
            st.error(f"Failed to run Report 8: {e}")
        return

    if choice == "Show data":
        # Show table data
        st.subheader("Show table data")
        try:
            # fetch user table names
            tables = db.fetch_query("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
            table_names = [t[0] for t in tables]
        except Exception as e:
            # Throw error message
            st.error(f"Could not fetch table list: {e}")
            return

        if not table_names:
            # no user tables found
            st.info("No user tables found in the database.")
            return

        # table selectbox
        selected_table = st.selectbox("Select table to view", options=table_names)
        if not selected_table:
            return

        # input for max rows
        max_rows = st.number_input("Max rows to fetch (0 = all)", min_value=0, value=500, step=100)
        try:
            # fetch column info for the selected table
            cols_info = db.fetch_query(f'PRAGMA table_info("{selected_table}")')
            cols = [c[1] for c in cols_info]
        except Exception as e:
            # Throw error message
            st.error(f"Could not fetch columns for {selected_table}: {e}")
            return

        # fetch data from the selected table
        fetch_sql = f'SELECT * FROM "{selected_table}"'
        if int(max_rows) > 0:
            fetch_sql += f' LIMIT {int(max_rows)}'

        try:
            # execute fetch query
            rows = db.fetch_query(fetch_sql)
            if not rows:
                st.info("Table is empty.")
                return
            # build DataFrame for display
            df = pd.DataFrame(rows, columns=cols)
            st.dataframe(df)
            st.write(f"Rows: {len(df)} — Columns: {len(cols)}")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to fetch data from {selected_table}: {e}")
        return

    if choice == "Create tables":
        # Create tables
        st.subheader("Create / Recreate Database Tables")
        if st.button("Create Tables Now"):
            db.create_all_tables()
            st.success("Database tables created or verified.")
        # show existing tables for visibility
        try:
            # fetch user table names
            tables = db.fetch_query("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            if tables:
                # build DataFrame for display
                tables_df = pd.DataFrame(tables, columns=["Table"])
                st.table(tables_df)
            else:
                # no tables found
                st.info("No tables found in the database.")
        except Exception as e:
            # Throw error message
            st.error(f"Could not fetch tables: {e}")
        return

    if choice == "Drop tables":
        # Drop all tables
        st.subheader("Drop All Database Tables")
        st.warning("This will permanently drop all user tables in the database. This action cannot be undone.")
        st.markdown("Type DROP ALL in the box below and click the button to confirm.")
        confirm_text = st.text_input("Confirm text")
        drop_button = st.button("Drop All Tables")
        # handle drop action
        if drop_button:
            # check confirmation text
            if confirm_text.strip().upper() == "DROP ALL":
                try:
                    # drop all user tables
                    dropped = db.drop_all_tables()
                    if dropped:
                        st.success(f"Dropped {len(dropped)} tables:")
                        for t in dropped:
                            st.write(f"- {t}")
                    else:
                        st.info("No user tables were present to drop.")
                except Exception as e:
                    # Throw error message
                    st.error(f"Error while dropping tables: {e}")
            else:
                # confirmation text did not match
                st.error("Confirmation text did not match. Type DROP ALL to proceed.")
        # show current tables after attempted drop
        try:
            # fetch user table names
            tables = db.fetch_query("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            if tables:
                # build DataFrame for display
                tables_df = pd.DataFrame(tables, columns=["Table"])
                st.table(tables_df)
            else:
                st.info("No tables found in the database.")
        except Exception as e:
            # Throw error message
            st.error(f"Could not fetch tables: {e}")
        return

    if choice == "Insert data":
        # Insert sample data
        st.subheader("Insert Sample Data Sets")
        st.info("These helpers are used to populate the database with sample data.")

        # checkboxes for each available insert helper
        cb_bands = st.checkbox("Insert bands data", value=False)
        cb_musicians = st.checkbox("Insert musicians data", value=False)
        cb_skills = st.checkbox("Insert musical skills data", value=False)
        cb_musician_skills = st.checkbox("Insert musician-musical-skill data", value=False)
        cb_performances = st.checkbox("Insert performances data", value=False)
        cb_cities = st.checkbox("Insert cities data", value=False)
        cb_music_types = st.checkbox("Insert music types data", value=False)
        cb_music_events = st.checkbox("Insert music events data", value=False)
        cb_event_locations = st.checkbox("Insert event locations data", value=False)
        cb_event_types = st.checkbox("Insert event types data", value=False)

        # buttons to insert selected or all data
        insert_selected = st.button("Insert selected data")
        insert_all = st.button("Insert all sample data")

        # helper to run insert and report success/failure
        def run_insert(name, fn):
            '''
            Run an insert function and report success or failure.
            :param name: Name of the dataset being inserted
            :param fn: Function to call for insertion
            :return: None
            '''
            try:
                fn()
                st.success(f"Inserted: {name}")
            except Exception as e:
                st.error(f"Failed to insert {name}: {e}")

        if insert_selected:
            # insert only selected datasets
            if not any([cb_bands, cb_musicians, cb_skills, cb_musician_skills, cb_performances, cb_cities, cb_music_types, cb_music_events, cb_event_locations, cb_event_types]):
                st.warning("No datasets selected. Check the boxes for the datasets you want to insert.")
            else:
                if cb_bands:
                    run_insert('bands', db.insert_bands_table_data)
                if cb_musicians:
                    run_insert('musicians', db.insert_musicians_table_data)
                if cb_skills:
                    run_insert('musical_skills', db.insert_musical_skills_table_data)
                if cb_musician_skills:
                    run_insert('musician_musicalskills', db.insert_musician_musical_skills_table_data)
                if cb_performances:
                    run_insert('performances', db.insert_performances_table_data)
                if cb_cities:
                    run_insert('cities', db.insert_cities_table_data)
                if cb_music_types:
                    run_insert('music_types', db.insert_music_types_table_data)
                if cb_music_events:
                    run_insert('music_events', db.insert_music_events_table_data)
                if cb_event_locations:
                    run_insert('event_locations', db.insert_event_location_table_data)
                if cb_event_types:
                    run_insert('event_types', db.insert_event_type_table_data)

        if insert_all:
            # run all inserts in an order fulfilling the relationships between tables and report per-step
            run_insert('cities', db.insert_cities_table_data)
            run_insert('music_types', db.insert_music_types_table_data)
            run_insert('event_locations', db.insert_event_location_table_data)
            run_insert('event_types', db.insert_event_type_table_data)
            run_insert('musical_skills', db.insert_musical_skills_table_data)
            run_insert('bands', db.insert_bands_table_data)
            run_insert('musicians', db.insert_musicians_table_data)
            run_insert('musician_musicalskills', db.insert_musician_musical_skills_table_data)
            run_insert('music_events', db.insert_music_events_table_data)
            run_insert('performances', db.insert_performances_table_data)

        # show current tables for visibility
        try:
            # fetch user table names
            tables = db.fetch_query("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            if tables:
                # build DataFrame for display
                tables_df = pd.DataFrame(tables, columns=["Table"])
                st.table(tables_df)
            else:
                st.info("No tables found in the database.")
        except Exception as e:
            # Throw error message
            st.error(f"Could not fetch tables: {e}")
        return

    if choice == "Bands":
        # Bands management
        st.subheader("Manage Bands")

        # Add Band form as a Streamlit form
        with st.form("add_band_form"):
            # input fields for band details
            band_name = st.text_input("Band Name")
            date_established = st.text_input("Date established (YYYY-MM-DD or ISO)")
            number_of_members = st.text_input("Number of members")

            # choose city from lookup
            cities = db.fetch_query("SELECT city_id, city_name FROM cities ORDER BY city_name")
            city_options = {c[1]: c[0] for c in cities}
            if city_options:
                city_name = st.selectbox("City", options=list(city_options.keys()))
                selected_city_id = city_options[city_name]
            else:
                st.warning("Please add cities first.")
                selected_city_id = None

            # music type
            music_types = db.fetch_query("SELECT music_type_id, music_type_name FROM music_type ORDER BY music_type_name")
            music_options = {m[1]: m[0] for m in music_types}
            if music_options:
                music_type_name = st.selectbox("Music Type", options=list(music_options.keys()))
                selected_music_type_id = music_options[music_type_name]
            else:
                st.warning("Please add music types first.")
                selected_music_type_id = None

            # other input fields for band details
            is_complete = st.checkbox("Is complete band (ready)", value=False)
            contact_email = st.text_input("Contact email")
            contact_phone = st.text_input("Contact phone")
            website = st.text_input("Website")
            instagram = st.text_input("Instagram")

            submitted = st.form_submit_button("Add Band")
            if submitted:
                # validate inputs

                if not band_name:
                    st.error("Band name is required.")
                    return

                if not date_established:
                    st.error("Date established is required.")
                    return

                try:
                    # try to parse date to ensure valid format
                    datetime.datetime.fromisoformat(date_established)
                except ValueError:
                    st.error("Date established must be in valid YYYY-MM-DD or ISO format.")
                    return

                if not number_of_members:
                    st.error("Number of members is required.")
                    return

                try:
                    int(number_of_members)
                except ValueError:
                    st.error("Number of members must be a valid integer.")
                    return

                if int(number_of_members) <= 0:
                    st.error("Number of members must be a positive integer.")
                    return


                if selected_city_id is None:
                    st.error("Select a city before adding the band.")
                    return

                try:
                    # insert the new band record
                    db.execute_query(
                        "INSERT INTO bands (band_name, date_established, number_of_members, city_id, music_type_id, is_complete, contact_email, contact_phone, website, instagram) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (band_name, date_established if date_established else None, int(number_of_members), selected_city_id, selected_music_type_id, 1 if is_complete else 0, contact_email if contact_email else None, contact_phone if contact_phone else None, website if website else None, instagram if instagram else None)
                    )
                    st.success("Band added successfully!")
                    safe_rerun()
                except Exception as e:
                    # Throw error message
                    st.error(f"Failed to add band: {e}")

        st.subheader("All Bands")
        # show full band details joining cities and music types, manager from musicians (is_band_manager)
        bands_data = db.fetch_query('''
            SELECT b.band_id,
                   b.band_name,
                   DATE(replace(b.date_established, 'T', ' ')) AS date_established,
                   b.number_of_members,
                   COALESCE(c.city_name, '') AS city_name,
                   COALESCE(mt.music_type_name, '') AS music_type,
                   b.is_complete,
                   COALESCE(b.contact_email, '') AS contact_email,
                   COALESCE(b.contact_phone, '') AS contact_phone,
                   COALESCE(b.website, '') AS website,
                   COALESCE(b.instagram, '') AS instagram,
                   (SELECT m.musician_name || ' ' || COALESCE(m.musician_last_name, '') FROM musicians m WHERE m.band_id = b.band_id AND m.is_band_manager = 1 LIMIT 1) AS manager_name
            FROM bands b
            LEFT JOIN cities c ON b.city_id = c.city_id
            LEFT JOIN music_type mt ON b.music_type_id = mt.music_type_id
            ORDER BY b.band_name
        ''')
        if bands_data:
            # build DataFrame for display
            bands_df = pd.DataFrame(bands_data, columns=["ID", "Name", "Date Established", "Members", "City", "Music Type", "Is Complete", "Email", "Phone", "Website", "Instagram", "Manager"])
            # present is_complete as boolean
            bands_df["Is Complete"] = bands_df["Is Complete"].apply(lambda v: True if v == 1 or v is True else False)
            st.dataframe(bands_df)

    if choice == "Band Update":
        # Band Update management
        st.subheader("Band Update — edit band details")
        # load bands for selection
        try:
            # fetch band ids and names
            bands_rows = db.fetch_query("SELECT band_id, band_name FROM bands ORDER BY band_name")
        except Exception as e:
            st.error(f"Could not load bands: {e}")
            bands_rows = []

        if not bands_rows:
            # no bands found
            st.info("No bands available. Add bands first.")
        else:
            # band selectbox
            band_options = {r[1]: r[0] for r in bands_rows}
            selected_band_name = st.selectbox("Select band to update", options=list(band_options.keys()))
            selected_band_id = band_options[selected_band_name]

            # fetch full band record
            try:
                band_row = db.fetch_query("SELECT band_id, band_name, date_established, number_of_members, city_id, music_type_id, is_complete, contact_email, contact_phone, website, instagram FROM bands WHERE band_id=?", (selected_band_id,))
                band = band_row[0] if band_row else None
            except Exception as e:
                st.error(f"Failed to load band details: {e}")
                band = None

            if band:
                # Edit form
                with st.form(f"edit_band_{selected_band_id}"):
                    band_name = st.text_input("Band Name", value=band[1])
                    date_established = st.text_input("Date established (YYYY-MM-DD or ISO)", value=band[2] if band[2] else "")
                    number_of_members = st.number_input("Number of members", min_value=0, value=int(band[3]) if band[3] is not None else 0)

                    # city select
                    cities = db.fetch_query("SELECT city_id, city_name FROM cities ORDER BY city_name")
                    city_options = {c[1]: c[0] for c in cities}
                    if city_options:
                        current_city = next((name for name, cid in city_options.items() if cid == band[4]), None)
                        city_choice = st.selectbox("City", options=list(city_options.keys()), index=list(city_options.keys()).index(current_city) if current_city in city_options else 0)
                        city_id = city_options[city_choice]
                    else:
                        st.warning("No cities available. Add cities first.")
                        city_id = None

                    # music type
                    music_types = db.fetch_query("SELECT music_type_id, music_type_name FROM music_type ORDER BY music_type_name")
                    music_options = {m[1]: m[0] for m in music_types}
                    if music_options:
                        current_mt = next((name for name, mid in music_options.items() if mid == band[5]), None)
                        mt_choice = st.selectbox("Music Type", options=list(music_options.keys()), index=list(music_options.keys()).index(current_mt) if current_mt in music_options else 0)
                        music_type_id = music_options[mt_choice]
                    else:
                        st.warning("No music types available. Add music types first.")
                        music_type_id = None

                    # other fields
                    is_complete = st.checkbox("Is complete band (ready)", value=True if band[6] == 1 else False)
                    contact_email = st.text_input("Contact email", value=band[7] if band[7] else "")
                    contact_phone = st.text_input("Contact phone", value=band[8] if band[8] else "")
                    website = st.text_input("Website", value=band[9] if band[9] else "")
                    instagram = st.text_input("Instagram", value=band[10] if band[10] else "")

                    submit_update = st.form_submit_button("Update Band")
                    if submit_update:
                        # input validation
                        if not band_name:
                            st.error("Band name is required.")
                            return

                        if not date_established:
                            st.error("Date established is required.")
                            return

                        try:
                            datetime.datetime.fromisoformat(date_established)
                        except ValueError:
                            st.error("Date established must be in valid YYYY-MM-DD or ISO format.")
                            return

                        if not number_of_members or int(number_of_members) <= 0:
                            st.error("Number of members must be a positive integer.")
                            return

                        if city_id is None:
                            st.error("Select a city before updating the band.")
                            return

                        try:
                            # update the band record
                            db.execute_query(
                                "UPDATE bands SET band_name=?, date_established=?, number_of_members=?, city_id=?, music_type_id=?, is_complete=?, contact_email=?, contact_phone=?, website=?, instagram=? WHERE band_id=?",
                                (band_name, date_established if date_established else None, int(number_of_members), city_id, music_type_id, 1 if is_complete else 0, contact_email if contact_email else None, contact_phone if contact_phone else None, website if website else None, instagram if instagram else None, selected_band_id)
                            )
                            st.success("Band updated successfully!")
                            safe_rerun()
                        except Exception as e:
                            # Throw error message
                            st.error(f"Failed to update band: {e}")

                # show all bands below as a DataFrame
                st.subheader("All Bands")
                # fetch full band details
                bands_data = db.fetch_query('''
                    SELECT b.band_id,
                           b.band_name,
                           DATE(replace(b.date_established, 'T', ' ')) AS date_established,
                           b.number_of_members,
                           COALESCE(c.city_name, '') AS city_name,
                           COALESCE(mt.music_type_name, '') AS music_type,
                           b.is_complete,
                           COALESCE(b.contact_email, '') AS contact_email,
                           COALESCE(b.contact_phone, '') AS contact_phone,
                           COALESCE(b.website, '') AS website,
                           COALESCE(b.instagram, '') AS instagram
                    FROM bands b
                    LEFT JOIN cities c ON b.city_id = c.city_id
                    LEFT JOIN music_type mt ON b.music_type_id = mt.music_type_id
                    ORDER BY b.band_name
                ''')
                if bands_data:
                    # build DataFrame for display
                    df = pd.DataFrame(bands_data, columns=["ID","Name","Date Established","Members","City","Music Type","Is Complete","Email","Phone","Website","Instagram"])
                    df["Is Complete"] = df["Is Complete"].apply(lambda v: True if v == 1 or v is True else False)
                    st.dataframe(df)
            else:
                # band not found
                st.error("Could not load selected band details.")

    elif choice == "Musicians":
        # Musicians management
        st.subheader("Manage Musicians")

        with st.form("add_musician_form"):
            # collect basic musician info plus last name, age and manager flag
            musician_name = st.text_input("First name")
            musician_last_name = st.text_input("Last name")
            musician_age = st.text_input("Age")
            is_band_manager = st.checkbox("Is band manager", value=False)

            # choose band to attach musician to
            bands = db.fetch_query("SELECT band_id, band_name FROM bands")
            band_options = {b[1]: b[0] for b in bands}
            if band_options:
                # selectbox for bands
                band_name = st.selectbox("Band", options=list(band_options.keys()))
            else:
                # no bands available
                st.warning("Please add bands first.")
                band_name = None

            submitted = st.form_submit_button("Add Musician")
            if submitted:
                # inputs validation

                if not musician_name:
                    st.error("Musician first name cannot be empty.")
                    return

                if not musician_last_name:
                    st.error("Musician last name cannot be empty.")
                    return

                if not band_name:
                    st.error("Please select a band.")
                    return

                if not musician_age:
                    st.error("Musician age cannot be empty.")
                    return

                try:
                    int(musician_age)
                except ValueError:
                    st.error("Musician age must be a valid integer.")
                    return

                if musician_age and (int(musician_age) < 10 or int(musician_age) > 90):
                    st.error("Musician age must be between 10 and 90.")
                    return

                band_id = band_options[band_name]
                # store the additional attributes in the musicians table
                try:
                    # insert new musician record
                    db.execute_query(
                        "INSERT INTO musicians (musician_name, musician_last_name, musician_age, is_band_manager, band_id) VALUES (?, ?, ?, ?, ?)",
                        (musician_name, musician_last_name if musician_last_name else None, int(musician_age), 1 if is_band_manager else 0, band_id)
                    )
                    st.success("Musician added successfully!")
                    safe_rerun()
                except Exception as e:
                    # Throw error message
                    st.error(f"Failed to add musician: {e}")

        st.subheader("All Musicians")
        # show extended musician information if available
        try:
            # fetch musician details including last name, age, manager flag, and band name
            musicians_data = db.fetch_query("SELECT m.musician_id, m.musician_name, m.musician_last_name, m.musician_age, m.is_band_manager, b.band_name FROM musicians m LEFT JOIN bands b ON m.band_id = b.band_id")
        except Exception as e:
            # Throw error message
            st.error(f"Failed to load musicians: {e}")
            musicians_data = []

        if musicians_data:
            # build DataFrame for display
            musicians_df = pd.DataFrame(musicians_data, columns=["ID", "First Name", "Last Name", "Age", "Is Manager", "Band"])
            # nicer presentation for boolean manager flag by converting 0/1 to False/True
            if "Is Manager" in musicians_df.columns:
                musicians_df["Is Manager"] = musicians_df["Is Manager"].apply(lambda v: True if v == 1 or v is True else False)
            st.dataframe(musicians_df)

    elif choice == "Skills":
        # Musical Skills management
        st.subheader("Manage Skills")

        with st.form("add_skill_form"):
            skill_name = st.text_input("Skill Name")
            submitted = st.form_submit_button("Add Skill")
            if submitted:
                # input validation
                if not skill_name:
                    st.error("Skill name cannot be empty.")
                    return
                try:
                    # insert new skill record
                    db.execute_query("INSERT INTO skills (skill_name) VALUES (?)", (skill_name,))
                    st.success("Skill added successfully!")
                except:
                    # handle duplicate skill names
                    st.error("Skill already exists.")

        st.subheader("All Skills")
        # show all skills
        skills_data = db.fetch_query("SELECT * FROM skills")
        if skills_data:
            # build DataFrame for display
            skills_df = pd.DataFrame(skills_data, columns=["ID", "Name"])
            st.dataframe(skills_df)

        st.subheader("Assign Skill to Musician")
        with st.form("assign_skill_form"):
            # select musician and skill to assign
            musicians = db.fetch_query("SELECT musician_id, musician_name FROM musicians")
            musician_options = {m[1]: m[0] for m in musicians}
            skills = db.fetch_query("SELECT skill_id, skill_name FROM skills")
            skill_options = {s[1]: s[0] for s in skills}

            if musician_options and skill_options:
                # selectboxes for musician and skill
                musician_name = st.selectbox("Musician", options=list(musician_options.keys()))
                skill_name = st.selectbox("Skill", options=list(skill_options.keys()))
                submitted = st.form_submit_button("Assign Skill")
                if submitted:
                    musician_id = musician_options[musician_name]
                    skill_id = skill_options[skill_name]
                    try:
                        # insert into junction table
                        db.execute_query("INSERT INTO musician_skills (musician_id, skill_id) VALUES (?, ?)", (musician_id, skill_id))
                        st.success("Skill assigned successfully!")
                    except:
                        # handle duplicate assignments
                        st.error("This skill is already assigned to the musician.")
            else:
                # warning if no musicians or skills available
                st.warning("Add musicians and skills first.")


    elif choice == "Events":
        # Events management
        st.subheader("Manage Events")
        # Use event_location and event_type lookup tables. events table stores event_location_id and event_type_id.
        try:
            # load event locations and types for selection
            location_rows = db.fetch_query("SELECT event_location_id, event_location_name FROM event_location ORDER BY event_location_name")
            type_rows = db.fetch_query("SELECT event_type_id, event_type_name FROM event_type ORDER BY event_type_name")
        except Exception as e:
            # Throw error message
            st.error(f"Could not load event locations/types: {e}")
            location_rows = []
            type_rows = []

        with st.form("add_event_form"):
            event_name = st.text_input("Event Name")
            event_date = st.date_input("Event Date")

            if location_rows:
                # build location selection
                loc_options = {r[1]: r[0] for r in location_rows}
                selected_loc = st.selectbox("Location", options=list(loc_options.keys()))
                selected_loc_id = loc_options[selected_loc]
            else:
                # warning if no locations available
                st.warning("No event locations available. Insert event locations first.")
                selected_loc_id = None

            if type_rows:
                # build type selection
                type_options = {r[1]: r[0] for r in type_rows}
                selected_type = st.selectbox("Event Type", options=list(type_options.keys()))
                selected_type_id = type_options[selected_type]
            else:
                # warning if no types available
                st.warning("No event types available. Insert event types first.")
                selected_type_id = None

            submitted = st.form_submit_button("Add Event")
            if submitted:
                # input validation
                if not event_name:
                    st.error("Event name is required.")
                elif selected_loc_id is None or selected_type_id is None:
                    st.error("Select a location and an event type before adding the event.")
                else:
                    # insert new event record
                    db.execute_query("INSERT INTO events (event_name, event_date, event_location_id, event_type_id) VALUES (?, ?, ?, ?)",
                                     (event_name, str(event_date), selected_loc_id, selected_type_id))
                    st.success("Event added successfully!")

        st.subheader("All Events")
        # show events with location and type names
        try:
            # fetch event details with joins to location and type tables
            events_data = db.fetch_query('''
                SELECT e.event_id,
                       e.event_name,
                       DATE(replace(e.event_date, 'T', ' ')) AS event_date,
                       COALESCE(el.event_location_name, '') AS location_name,
                       COALESCE(et.event_type_name, '') AS event_type_name
                FROM events e
                LEFT JOIN event_location el ON e.event_location_id = el.event_location_id
                LEFT JOIN event_type et ON e.event_type_id = et.event_type_id
                ORDER BY e.event_date DESC
            ''')
        except Exception as e:
            # Throw error message
            st.error(f"Could not load events: {e}")
            events_data = []

        if events_data:
            # build DataFrame for display
            events_df = pd.DataFrame(events_data, columns=["ID", "Name", "Date", "Location", "Type"])
            st.dataframe(events_df)

    if choice == "Delete Event":
        # Delete Event management
        st.subheader("Delete Event")
        st.warning("Warning: deleting an event will also delete all associated performances. This action cannot be undone.")
        try:
            # load events for selection
            event_rows = db.fetch_query("SELECT event_id, event_name, event_date FROM events ORDER BY event_date DESC, event_name")
        except Exception as e:
            # Throw error message
            st.error(f"Could not load events: {e}")
            event_rows = []

        if not event_rows:
            # no events found
            st.info("No events available to delete.")
        else:
            # build display mapping
            display_opts = [f"{r[0]} - {r[1]} ({r[2]})" if r[2] else f"{r[0]} - {r[1]}" for r in event_rows]
            id_map = {opt: r[0] for opt, r in zip(display_opts, event_rows)}
            selected_display = st.selectbox("Select event to delete", options=display_opts)

            # confirmation checkbox
            confirm = st.checkbox("I understand that deleting this event will remove all associated performances")
            if st.button("Delete selected event"):
                if not confirm:
                    # require confirmation
                    st.error("Please confirm deletion by checking the box above.")
                else:
                    # perform deletion
                    selected_id = id_map.get(selected_display)
                    try:
                        # remove dependent performances first to preserve referential integrity
                        db.execute_query("DELETE FROM performances WHERE event_id=?", (selected_id,))
                        db.execute_query("DELETE FROM events WHERE event_id=?", (selected_id,))
                        st.success(f"Deleted event and its performances: {selected_display}")
                        safe_rerun()
                    except Exception as e:
                        # Throw error message
                        st.error(f"Failed to delete event: {e}")

    elif choice == "Performances":
        # Performances management
        st.subheader("Manage Performances")
        # Add Performance form
        with st.form("add_performance_form"):
            # select band and event for performance
            bands = db.fetch_query("SELECT band_id, band_name FROM bands")
            band_options = {b[1]: b[0] for b in bands}
            events = db.fetch_query("SELECT event_id, event_name FROM events")
            event_options = {e[1]: e[0] for e in events}

            if band_options and event_options:
                # selectboxes for band and event
                band_name = st.selectbox("Band", options=list(band_options.keys()))
                event_name = st.selectbox("Event", options=list(event_options.keys()))
                rating = st.slider("Rating", 1.0, 5.0, 3.0, 0.5)
                revenue = st.text_input("Performance Revenue")
                submitted = st.form_submit_button("Add Performance")
                if submitted:
                    try:
                        # validate and insert performance record
                        revenue_value = float(revenue)
                        if revenue_value < 0:
                            st.error("Revenue cannot be negative.")
                            return
                        band_id = band_options[band_name]
                        event_id = event_options[event_name]
                        # insert new performance record
                        db.execute_query("INSERT INTO performances (band_id, event_id, rating, revenue) VALUES (?, ?, ?, ?)",
                                         (band_id, event_id, rating, revenue_value))
                        st.success("Performance added successfully!")
                    except Exception as e:
                        # Throw error message
                        st.error(f"Failed to add performance: {e}")
            else:
                # warning if no bands or events available
                st.warning("Add bands and events first.")

        st.subheader("All Performances")
        # show performances with band and event names
        performances_data = db.fetch_query("""
            SELECT p.performance_id, b.band_name, e.event_name, p.rating, p.revenue
            FROM performances p
            JOIN bands b ON p.band_id = b.band_id
            JOIN events e ON p.event_id = e.event_id
        """)
        if performances_data:
            performances_df = pd.DataFrame(performances_data, columns=["ID", "Band", "Event", "Rating", "Revenue"])
            st.dataframe(performances_df)



if __name__ == '__main__':
    main()