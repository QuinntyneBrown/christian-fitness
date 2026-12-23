# Christian Fitness research

These folders hold dated editorial leads. They do not feed the production importer. A listing identifies a public business or program. It does not establish availability, religious affiliation, professional registration or approval by Christian Fitness.

## Run the search again

1. In Tutti, open Workflows, choose Upload workflow and select [community-research.tutti.json](community-research.tutti.json). Save it as a template.
2. Choose `Christian`, `fitness` or `both` for the community. The last option includes stories from either community plus stories where they intersect. The `both` label on an individual record means the two intersect.
3. Supply the centre postal code for the professional search. The default radius is 10 km. The story lookback defaults to 30 days. The event window always covers the remaining hours of the Toronto start date and the following 29 calendar days.
4. Run the four independent searches. Download each job’s JSON from the workflow artifacts. A job may report gaps. Missing evidence is a reason to leave an item out.
5. Review the sources, dates and locations before publication. Merge duplicate listings, remove private information and keep community labels separate from claims about individuals. Store the four reviewed files in a folder named for the Toronto run date. Submit the folder for review against main.

## Reading a digest

Each file has an `asOf` date, an `items` array and coverage notes under `gaps`. Each item has a category, searchable tags, an original summary, a source link and a check date. Filter by `publishedOn` for stories and by `date` and `startTime` for events. All event times use America/Toronto. Check the organizer’s page for changes before travelling.

The workflow produces research artifacts. Editorial review and GitHub publication are separate steps. To adapt a lead for the site, follow the [site content guide](../README.md) and recheck the source.
