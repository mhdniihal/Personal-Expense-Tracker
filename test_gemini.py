
import streamlit as st
import requests

st.set_page_config(page_title="Gemini API Test")

st.title("🤖 Gemini API Connection Test")

if st.button("Test Gemini Connection"):

    try:
        api_key = st.secrets["GEMINI_API_KEY"]

        url = (
             "https://generativelanguage.googleapis.com/"
            "v1beta/models/gemini-3.5-flash-lite:generateContent"
        )

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        }

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": "Say hello in one short sentence."
                        }
                    ]
                }
            ]
        }

        with st.spinner("Connecting to Gemini..."):

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=(10, 30)
            )

        # Display HTTP status
        st.write("HTTP Status:", response.status_code)

        # Check successful response
        if response.status_code == 200:

            result = response.json()

            st.success("Gemini Connected Successfully!")

            answer = result["candidates"][0]["content"]["parts"][0]["text"]

            st.write("Gemini Response:")
            st.success(answer)

        else:

            st.error("Gemini API returned an error.")

            st.json(response.json())

    except requests.exceptions.Timeout:
        st.error("Request timed out. Check your internet connection.")

    except requests.exceptions.RequestException as e:
        st.error("Network error occurred.")
        st.code(str(e))

    except KeyError:
        st.error("GEMINI_API_KEY not found in Streamlit secrets.")

    except Exception as e:
        st.error("Unexpected error occurred.")
        st.code(f"{type(e).__name__}: {str(e)}")
