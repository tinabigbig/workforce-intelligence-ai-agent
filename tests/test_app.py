from streamlit.testing.v1 import AppTest

def test_dashboard_query():
    app=AppTest.from_file("app.py",default_timeout=30).run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    assert any(x.value=="Vendor Spend" for x in app.subheader)
