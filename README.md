# Trivially Relevant v2
Tap anywhere, get a fact. Statements only — no trivia questions (Dwight's rule).

## Run
    pip install -r requirements.txt
    NASA_API_KEY=your_key uvicorn main:app --port 8080

## What changed from v1
- Fixed missing `Response` import that crashed `/get-discovery`
- NASA key moved to `NASA_API_KEY` env var (rotate the old public one)
- 4s timeouts, tries up to 3 sources, local fallback facts if all fail
- Per-visitor tap counter (cookie) so the tip prompt is every 10th tap per person
- NASA APOD cached for the day
- 13 free fact sources: NASA, Wikipedia, Numbers, Useless Facts, Advice Slip,
  Quotable, PoetryDB, Art Institute of Chicago, xkcd, REST Countries,
  PokeAPI, USGS earthquakes, Open-Meteo (York, PA weather)
- Tip jar slot configurable via TIP_TEXT / TIP_URL / TIP_EVERY (TIP_URL empty until a tip account exists; button shows 'Tip Jar Coming Soon')

## Monetization path
1. Tip jar every 10th tap until traffic exists; then sell that slot to local businesses directly.
2. EthicalAds / Carbon Ads once traffic justifies it.
3. Paid APIs (API Ninjas, GNews, Spoonacular) only when revenue > cost.

## Publish (planned)
GitHub repo -> Render free web service (render.yaml included).
Render deploys automatically on every push to main. Free tier sleeps
after 15 min idle and takes ~1 min to wake; upgrade or move hosts if
traffic makes that hurt. Set NASA_API_KEY and TIP_URL in Render's
environment settings, never in the repo.
