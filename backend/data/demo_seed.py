"""Realistic demo seed data for GTM Automation demo user."""

DEMO_PROJECT = {
    "name": "Demo Project — SaaS Outreach",
    "description": "Pre-loaded sample go-to-market campaign for a B2B SaaS product targeting mid-market companies.",
    "status": "active"
}

DEMO_ICPS = [
    {
        "name": "Mid-Market SaaS Buyers",
        "description": "VP-level buyers at 50-500 employee SaaS companies",
        "target_industries": '["SaaS", "Cloud Infrastructure"]',
        "target_geographies": '["US", "UK", "Canada"]',
        "target_company_sizes": '["51-200", "201-500"]',
        "target_personas": '["VP of Sales", "Head of RevOps"]',
        "pain_points": '["Manual reporting", "Lead scoring accuracy", "Sales cycle length"]',
        "offer_summary": "AI-powered pipeline automation",
        "value_proposition": "Cut deal cycles by 30% with automated lead scoring",
        "status": "active"
    },
    {
        "name": "Enterprise RevOps Leaders",
        "description": "RevOps directors at 500+ employee B2B companies",
        "target_industries": '["Enterprise Software", "Financial Services"]',
        "target_geographies": '["US", "EU"]',
        "target_company_sizes": '["501-1000", "1000+"]',
        "target_personas": '["VP RevOps", "Chief Revenue Officer"]',
        "pain_points": '["Data silos", "Forecast accuracy", "Pipeline visibility"]',
        "offer_summary": "Unified GTM intelligence platform",
        "value_proposition": "Single source of truth for revenue operations",
        "status": "active"
    },
    {
        "name": "Growth-Stage Startups",
        "description": "Seed to Series B startups scaling their first GTM motion",
        "target_industries": '["B2B SaaS", "Fintech", "HR Tech"]',
        "target_geographies": '["US", "UK"]',
        "target_company_sizes": '["11-50", "51-200"]',
        "target_personas": '["Founder", "Head of Sales"]',
        "pain_points": '["No dedicated RevOps", "Manual outreach", "Unclear ICP"]',
        "offer_summary": "Starter GTM automation kit",
        "value_proposition": "Go from zero to structured outreach in one day",
        "status": "active"
    }
]

DEMO_COMPANIES = [
    {"name": "Acme Corp", "domain": "acmecorp.demo", "industry": "SaaS", "employee_count": 250, "country": "US", "status": "active"},
    {"name": "TechScale Inc", "domain": "techscale.demo", "industry": "Cloud Infrastructure", "employee_count": 150, "country": "US", "status": "active"},
    {"name": "RevFlow Ltd", "domain": "revflow.demo", "industry": "Financial Services", "employee_count": 800, "country": "UK", "status": "active"},
    {"name": "GrowthOS", "domain": "growthos.demo", "industry": "B2B SaaS", "employee_count": 45, "country": "US", "status": "active"},
    {"name": "DataPulse", "domain": "datapulse.demo", "industry": "Analytics", "employee_count": 120, "country": "Canada", "status": "active"},
    {"name": "Nexus Software", "domain": "nexussw.demo", "industry": "Enterprise Software", "employee_count": 600, "country": "US", "status": "active"},
    {"name": "Streamline HQ", "domain": "streamlinehq.demo", "industry": "HR Tech", "employee_count": 75, "country": "UK", "status": "active"},
    {"name": "PipelineAI", "domain": "pipelineai.demo", "industry": "SaaS", "employee_count": 30, "country": "US", "status": "active"},
    {"name": "CloserLabs", "domain": "closerlabs.demo", "industry": "B2B SaaS", "employee_count": 90, "country": "US", "status": "active"},
    {"name": "OpsGrid", "domain": "opsgrid.demo", "industry": "RevOps", "employee_count": 200, "country": "US", "status": "active"},
]

DEMO_CONTACTS = [
    {"full_name": "Sarah Mitchell", "email": "sarah@acmecorp.demo", "title": "VP of Sales", "company_domain": "acmecorp.demo", "linkedin_url": "https://linkedin.com/in/sarahmitchell-demo", "status": "active"},
    {"full_name": "James Cortez", "email": "james@techscale.demo", "title": "Head of RevOps", "company_domain": "techscale.demo", "linkedin_url": "https://linkedin.com/in/jamescortez-demo", "status": "active"},
    {"full_name": "Lisa Wang", "email": "lisa@revflow.demo", "title": "Chief Revenue Officer", "company_domain": "revflow.demo", "linkedin_url": "https://linkedin.com/in/lisawang-demo", "status": "active"},
    {"full_name": "Tom Brennan", "email": "tom@growthos.demo", "title": "Founder & CEO", "company_domain": "growthos.demo", "linkedin_url": "https://linkedin.com/in/tombrennan-demo", "status": "active"},
    {"full_name": "Maria Torres", "email": "maria@datapulse.demo", "title": "VP of Sales", "company_domain": "datapulse.demo", "linkedin_url": "https://linkedin.com/in/mariatorres-demo", "status": "active"},
    {"full_name": "Kevin Park", "email": "kevin@nexussw.demo", "title": "VP RevOps", "company_domain": "nexussw.demo", "linkedin_url": "https://linkedin.com/in/kevinpark-demo", "status": "active"},
    {"full_name": "Rachel Brown", "email": "rachel@streamlinehq.demo", "title": "Head of Sales", "company_domain": "streamlinehq.demo", "linkedin_url": "https://linkedin.com/in/rachelbrown-demo", "status": "active"},
    {"full_name": "David Kim", "email": "david@pipelineai.demo", "title": "Founder", "company_domain": "pipelineai.demo", "linkedin_url": "https://linkedin.com/in/davidkim-demo", "status": "active"},
    {"full_name": "Aisha Johnson", "email": "aisha@closerlabs.demo", "title": "Head of Growth", "company_domain": "closerlabs.demo", "linkedin_url": "https://linkedin.com/in/aishajohnson-demo", "status": "active"},
    {"full_name": "Marcus Lee", "email": "marcus@opsgrid.demo", "title": "Director of RevOps", "company_domain": "opsgrid.demo", "linkedin_url": "https://linkedin.com/in/marcuslee-demo", "status": "active"},
    {"full_name": "Jennifer Zhao", "email": "jzhao@acmecorp.demo", "title": "Sales Director", "company_domain": "acmecorp.demo", "status": "active"},
    {"full_name": "Brian Walsh", "email": "bwalsh@techscale.demo", "title": "Growth Manager", "company_domain": "techscale.demo", "status": "active"},
    {"full_name": "Priya Sharma", "email": "priya@datapulse.demo", "title": "Business Development Lead", "company_domain": "datapulse.demo", "status": "active"},
    {"full_name": "Carlos Rivera", "email": "carlos@nexussw.demo", "title": "Sales Engineer", "company_domain": "nexussw.demo", "status": "active"},
    {"full_name": "Emma Wilson", "email": "emma@opsgrid.demo", "title": "Revenue Analyst", "company_domain": "opsgrid.demo", "status": "active"},
]
