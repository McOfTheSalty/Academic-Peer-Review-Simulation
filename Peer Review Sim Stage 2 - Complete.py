def main():
    import random
    import csv
    import os
    import math

    num_authors = 200
    expertise_areas = ['AI', 'Cybersecurity', 'Networks', 'Databases', 'Software engineering', 'Robotics',
                       'Mechanical Engineering', 'Physics', 'Chemistry', 'Biology']

    # Creation actors (authors)
    class Author:
        def __init__(self, id):
            # creating author traits
            self.id = id
            self.expertise = random.choice(expertise_areas)  # Assign expertise area
            self.expertise_level = "{0:.1f}".format(random.uniform(0.1, 1))
            self.busyness = "{0:.1f}".format(random.uniform(0.1, 1))
            self.review_capacity = max(1, int((1 - float(self.busyness)) * 20))
            self.max_produced_papers = max(1, int(float(self.expertise_level) * 10))
            self.commitance = "{0:.2f}".format(float(self.expertise_level) * (1 - float(self.busyness)))

        def __repr__(self):
            return f"author(id={self.id}, expertise:{self.expertise}, expertise_level:{self.expertise_level}, busyness:{self.busyness}, commitance:{self.commitance}, max_produced_papers:{self.max_produced_papers}, review_capacity:{self.review_capacity})"

    # limit author generation to 200
    authors = [Author(i) for i in range(num_authors)]

    # export generated authors to csv

    # Set directory path
    # Get the absolute path to directory of current code
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # create a path to actors.csv in the same directory
    file_path = os.path.join(script_dir, "actors.csv")

    if not os.path.exists("actors.csv"):

        # Create column headings
        header = ['id', 'expertise', 'expertise_level', 'busyness', 'review_capacity', 'max_produced_papers',
                  'commitance']

        # create & open CSV file for writing
        with open(file_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(header)

            for authors in authors:
                writer.writerow([
                    authors.id,
                    authors.expertise,
                    authors.expertise_level,
                    authors.busyness,
                    authors.review_capacity,
                    authors.max_produced_papers,
                    authors.commitance,
                ])

        print("CSV file created:", file_path)
    else:
        print("CSV file already exists. Skipping creation.")

    # call authors and attributes from the CSV and not the class, as the class changes everytime code is run. CSV is continuous.
    # Load authors from actors.csv
    authors_data = []

    # Read the data from the CSV file and convert the data types
    with open("actors.csv", "r") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Convert data types and append the corrected row to the authors_data list
            author = {
                'id': int(row['id']),
                'expertise': str(row['expertise']),
                'expertise_level': float(row['expertise_level']),
                'busyness': float(row['busyness']),
                'review_capacity': int(row['review_capacity']),
                'max_produced_papers': int(row['max_produced_papers']),
                'commitance': float(row['commitance']),
                'services_offered': 0,  # Initialize tracking of services
                'services_received': 0  # Initialize tracking of services
            }
            authors_data.append(author)

    # Print the authors data
    for author in authors_data:
        print(author)

    def review_completion_time(assignment_day, busyness):
        # 30 day (1 month) buffer period
        review_period = 30

        # adding randomness (+/- 10% around calculated value)
        random_factor = random.uniform(0.9, 1.1)
        # reviewer with busyness 0.1 will complete in approx 10% of timeframe
        # reviewer with busyness 0.9 will complete in approx 90% of timeframe
        days_to_complete = max(1, int(busyness * review_period * random_factor))

        return assignment_day + days_to_complete

    # calculate likeliness to review using CSV data, and paper subject
    def likeliness_to_review(author, paper_subject):
        expertise_match = 1.0 if author['expertise'] == paper_subject else 0.0
        busyness = author['busyness']
        likeliness = expertise_match * (1.0 - busyness)
        return likeliness

    def review_quality(author):
        base_commitance = float(author['commitance']) # get commitance value

        # Use exponential scaling to reduce the impact of low commitance
        scaled_commitance = math.exp(base_commitance - 1)  # Scale commitance to be more sensitive at higher values

        #apply standard deviation based on the scaled commitance
        std_dev = 0.2 * (1 - scaled_commitance)  # Less noise if more committed
        noise = random.gauss(0, std_dev)

        #calculate quality with noise impact
        quality = scaled_commitance + noise
        quality = max(0, min(1, quality))  # clamp value between 0 and 1
        return quality

    #function to calculate service ratio and assign priority
    def calculate_priority(author):
        offered = author['services_offered']
        received = author['services_received']
        total = offered + received

        # Avoid divide-by-zero and low denominator tricks
        if total == 0:
            return 2  # No activity, neutral priority

        balance = offered / total  #1.0 value means only offering, 0.0 value means only receiving

        # Apply thresholds
        if balance > 0.75 and total >= 6:
            return 1  # High contributor with decent volume
        elif balance < 0.4 and total >= 6:
            return 3  # Low contributor with decent volume
        else:
            return 2  # Everyone else (balanced or low activity)

    simulation_days = 365  # number of days the simulation runs for
    review_records = []  # stores review records
    papers_per_day = 5  # numbers of papers that will be released for review each day
    unreviewed_papers = []  # track papers still in rotation
    pending_papers = []  # papers waiting to be released into the system
    max_daily_attempts = 2  # reduced attempts per day for more realistic review timing

    # Track authors review counts to prevent breaching of capacity limits
    current_review_count = {author['id']: 0 for author in authors_data}

    # Track authors papers produced to prevent breaching of generation limit
    papers_produced = {author['id']: 0 for author in authors_data}

    # dictionaries to track services offered & recieved
    services_offered = {author['id']: 0 for author in authors_data}
    services_received = {author['id']: 0 for author in authors_data}

    for day in range(1, simulation_days + 1):
        print(f"\nDay {day}: Available to release {papers_per_day} papers")

        papers_added_today = 0
        production_probability = papers_per_day / len(authors_data) * 10

        # Generate papers from authors but put them in pending queue
        for author in authors_data:
            if papers_produced[author['id']] >= author['max_produced_papers']:
                continue

            if random.random() < production_probability * author['expertise_level']:
                # Calculate author priority based on their service ratio
                priority = calculate_priority({
                    'services_offered': services_offered[author['id']],
                    'services_received': services_received[author['id']]
                })

                paper = {
                    'subject': author['expertise'],  # ensure subject matches expertise area
                    'paper_author': author['id'],  # track who wrote the paper
                    'priority': priority,  # Assign priority level
                    'release_day': None,  # Will be set when actually released
                    'days_in_system': 0,
                    'reviewer_A': None,
                    'reviewer_B': None,
                    'reviewer_A_found_day': None,  # day reviewer found
                    'reviewer_B_found_day': None,  # day reviewer found
                    'reviewer_A_quality': None,  # review quality
                    'reviewer_B_quality': None,  # review quality
                    'reviewer_A_completion_day': None,  # day review completed
                    'reviewer_B_completion_day': None  # day review completed
                }
                pending_papers.append(paper)
                papers_produced[author['id']] += 1
                print(f"Author {author['id']} (expertise: {author['expertise']}, priority: {priority}) produced a paper - their {papers_produced[author['id']]} of {author['max_produced_papers']} max")

        # Sort pending papers by priority (1 is highest)
        pending_papers.sort(key=lambda x: x['priority'])

        # Take only top 50% of available papers
        papers_to_release = min(papers_per_day, len(pending_papers) // 2) if pending_papers else 0

        # Release papers from pending queue, highest priority first
        released_papers = 0
        papers_to_remove = []

        for paper in pending_papers:
            if released_papers >= papers_to_release:
                break

            paper['release_day'] = day
            unreviewed_papers.append(paper)
            papers_to_remove.append(paper)
            released_papers += 1
            print(f"Released paper from Author {paper['paper_author']} with priority {paper['priority']}")

        # Remove released papers from pending queue
        for paper in papers_to_remove:
            pending_papers.remove(paper)

        print(f"Total papers released today: {released_papers}")
        print(f"Total papers in review system: {len(unreviewed_papers)}")
        print(f"Papers still pending release: {len(pending_papers)}")

        # process each paper that needs reviewers
        papers_to_remove = []

        for paper in unreviewed_papers:
            paper['days_in_system'] += 1

            # Find reviewer A
            if paper['reviewer_A'] is None:
                attempts = 0
                while paper['reviewer_A'] is None and attempts < max_daily_attempts:
                    # pick a random author to try from expertise defined dictionary (used for realism as it is more accurate than sequential assignment)
                    author = random.choice(authors_data)

                    # prevent author of paper from being a reviewer
                    if author['id'] == paper['paper_author']:
                        continue

                    # Check if author has review capacity remaining
                    if current_review_count[author['id']] >= author['review_capacity']:
                        continue

                    # Check if author is likely to review
                    likeliness = likeliness_to_review(author, paper['subject'])
                    if random.random() < likeliness:  # Probabilistic acceptance - can be adjusted to using traits for more acurate probability.
                        paper['reviewer_A'] = author['id']
                        paper['reviewer_A_found_day'] = day
                        paper['reviewer_A_quality'] = review_quality(author)
                        paper['reviewer_A_completion_day'] = review_completion_time(day, author['busyness'])
                        current_review_count[author['id']] += 1
                        services_offered[author['id']] += 1
                        print(f"Assigned Reviewer A (ID: {author['id']}) to paper {paper['subject']} on day {day}, expected completion on day {paper['reviewer_A_completion_day']}")

                    attempts += 1

            # Find reviewer B (will only execute if reviewer A is found)
            if paper['reviewer_A'] is not None and paper['reviewer_B'] is None:
                attempts = 0
                while paper['reviewer_B'] is None and attempts < max_daily_attempts:
                    # Randomise author for attempt
                    author = random.choice(authors_data)

                    # prevent author of paper from being a reviewer
                    if author['id'] == paper['paper_author']:
                        continue

                    # Skip author if they have already been assigned as author A
                    if author['id'] == paper['reviewer_A']:
                        continue

                    # Checking author review capacity
                    if current_review_count[author['id']] >= author['review_capacity']:
                        continue

                    # Author likeliness to review
                    likeliness = likeliness_to_review(author, paper['subject'])
                    if random.random() < likeliness:
                        paper['reviewer_B'] = author['id']
                        paper['reviewer_B_found_day'] = day
                        paper['reviewer_B_quality'] = review_quality(author)
                        paper['reviewer_B_completion_day'] = review_completion_time(day, author['busyness'])
                        current_review_count[author['id']] += 1
                        services_offered[author['id']] += 1
                        print(f"Assigned Reviewer B (ID: {author['id']}) to paper {paper['subject']} on day {day}, expected completion on day {paper['reviewer_B_completion_day']}")

                    attempts += 1

            # Check if both reviewers have been found
            if (paper['reviewer_A'] is not None and paper['reviewer_B'] is not None and paper['reviewer_A_completion_day'] is not None and paper['reviewer_B_completion_day'] is not None and
                day >= max(paper['reviewer_A_completion_day'], paper['reviewer_B_completion_day'])):

                # Get the day when both reviews are completed
                review_completion_day = max(paper['reviewer_A_completion_day'], paper['reviewer_B_completion_day'])
                total_review_time = review_completion_day - paper['release_day']

                # Get the time taken to find both reviewers
                reviewer_assignment_time = max(paper['reviewer_A_found_day'], paper['reviewer_B_found_day']) - paper['release_day']

                # Calculate the actual review time
                actual_review_time = review_completion_day - max(paper['reviewer_A_found_day'], paper['reviewer_B_found_day'])

                # calculate average review time
                average_review_quality = (paper['reviewer_A_quality'] + paper['reviewer_B_quality']) / 2

                services_received[paper['paper_author']] += 2

                review_record = {
                    'release_day': paper['release_day'],
                    'reviewer_assignment_day': max(paper['reviewer_A_found_day'], paper['reviewer_B_found_day']),
                    'review_completion_day': review_completion_day,
                    'paper_subject': paper['subject'],
                    'paper_author': paper['paper_author'],
                    'paper_priority': paper['priority'],
                    'reviewer_A': paper['reviewer_A'],
                    'reviewer_B': paper['reviewer_B'],
                    'reviewer_A_found_day': paper['reviewer_A_found_day'],
                    'reviewer_B_found_day': paper['reviewer_B_found_day'],
                    'reviewer_A_completion_day': paper['reviewer_A_completion_day'],
                    'reviewer_B_completion_day': paper['reviewer_B_completion_day'],
                    'reviewer_A_quality': paper['reviewer_A_quality'],
                    'reviewer_B_quality': paper['reviewer_B_quality'],
                    'average_review_quality': average_review_quality,
                    'reviewer_assignment_time': reviewer_assignment_time,
                    'actual_review_time': actual_review_time,
                    'total_review_time': total_review_time,
                    'days_in_system': paper['days_in_system'],
                }

                review_records.append(review_record)
                papers_to_remove.append(paper)

                print(f"Paper {paper['subject']} (released day {paper['release_day']}, priority {paper['priority']}) completed review on day {review_completion_day}")
                print(f"Time to find reviewers: {reviewer_assignment_time} days, time to complete reviews: {actual_review_time} days")
                print(f"Total time from release to completion: {total_review_time} days")

        # Remove completed papers from unreviewed list
        for paper in papers_to_remove:
            unreviewed_papers.remove(paper)

        # Recalculate priorities for pending papers based on updated service metrics
        for paper in pending_papers:
            author_id = paper['paper_author']
            paper['priority'] = calculate_priority({
                'services_offered': services_offered[author_id],
                'services_received': services_received[author_id]
            })

        # Print daily summary
        print(f"End of Day {day}: {len(unreviewed_papers)} papers still pending review, {len(pending_papers)} papers awaiting release")
        print(f"Total completed reviews: {len(review_records)}")

        # Only proceed to next day if we're not approaching infinite loop
        if len(unreviewed_papers) > 1000:
            print("WARNING: Too many unreviewed papers. Stopping simulation.")
            break

        updated_authors = []
        for author in authors_data:
            author_id = author['id']
            offered = services_offered[author_id]
            received = services_received[author_id]
            total = offered + received

            # calculate service ratio and balance
            service_ratio = offered / max(1, received)
            service_balance = offered / total if total > 0 else 0.5

            # determine priority level based on the calculate_priority function
            priority_level = calculate_priority({
                'services_offered': offered,
                'services_received': received
            })

            updated_author = {
                'id': author_id,
                'expertise': author['expertise'],
                'expertise_level': author['expertise_level'],
                'busyness': author['busyness'],
                'review_capacity': author['review_capacity'],
                'max_produced_papers': author['max_produced_papers'],
                'commitance': author['commitance'],
                'services_offered': offered,
                'services_received': received,
                'service_ratio': round(service_ratio, 2),
                'service_balance': round(service_balance, 2),
                'total_services': total,
                'priority_level': priority_level
            }
            updated_authors.append(updated_author)

        # set path for actors_updated.csv
        actors_updated_path = os.path.join(script_dir, "actors_updated.csv")

        # define headers for the actors_updated CSV
        actors_updated_header = [
            'id', 'expertise', 'expertise_level', 'busyness', 'review_capacity',
            'max_produced_papers', 'commitance', 'services_offered', 'services_received',
            'service_ratio', 'service_balance', 'total_services', 'priority_level'
        ]

        # export updated authors to CSV
        with open(actors_updated_path, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=actors_updated_header)
            writer.writeheader()
            for author in updated_authors:
                writer.writerow(author)

        if review_records:
            review_records_path = os.path.join(script_dir, "review_records.csv")

            # Define headers for the review records CSV
            review_header = [
                'release_day', 'reviewer_assignment_day', 'review_completion_day',
                'paper_subject', 'paper_author', 'paper_priority',
                'reviewer_A', 'reviewer_B',
                'reviewer_A_found_day', 'reviewer_B_found_day',
                'reviewer_A_completion_day', 'reviewer_B_completion_day',
                'reviewer_A_quality', 'reviewer_B_quality', 'average_review_quality',
                'reviewer_assignment_time', 'actual_review_time', 'total_review_time',
                'days_in_system'
            ]

            # export review records to CSV
            with open(review_records_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(review_header)

                for record in review_records:
                    writer.writerow([
                        record['release_day'],
                        record['reviewer_assignment_day'],
                        record['review_completion_day'],
                        record['paper_subject'],
                        record['paper_author'],
                        record['paper_priority'],
                        record['reviewer_A'],
                        record['reviewer_B'],
                        record['reviewer_A_found_day'],
                        record['reviewer_B_found_day'],
                        record['reviewer_A_completion_day'],
                        record['reviewer_B_completion_day'],
                        record['reviewer_A_quality'],
                        record['reviewer_B_quality'],
                        record['average_review_quality'],
                        record['reviewer_assignment_time'],
                        record['actual_review_time'],
                        record['total_review_time'],
                        record['days_in_system']
                    ])

    # Print final statistics
    print("\n--- FINAL SIMULATION SUMMARY ---")
    print(f"Total simulation days: {day}")
    print(f"Total completed reviews: {len(review_records)}")
    print(f"Unreviewed papers remaining: {len(unreviewed_papers)}")
    print(f"Papers still waiting for release: {len(pending_papers)}")

    if review_records:
        avg_assignment_time = sum(record['reviewer_assignment_time'] for record in review_records) / len(review_records)
        avg_review_time = sum(record['actual_review_time'] for record in review_records) / len(review_records)
        avg_total_time = sum(record['total_review_time'] for record in review_records) / len(review_records)
        avg_quality = sum(record['average_review_quality'] for record in review_records) / len(review_records)

        print(f"\nTIME METRICS:")
        print(f"Finding reviewers: {avg_assignment_time:.1f} days")
        print(f"Completing reviews: {avg_review_time:.1f} days")
        print(f"Total process time: {avg_total_time:.1f} days")
        print(f"Average review quality: {avg_quality:.2f}")

        # Calculate papers with different reviewer days
        diff_days = sum(1 for r in review_records if r['reviewer_A_found_day'] != r['reviewer_B_found_day'])
        percent_diff = (diff_days / len(review_records)) * 100
        print(f"Papers with staggered reviewer assignment: {percent_diff:.1f}%")

        # Print author review distribution
        review_counts = {}
        for record in review_records:
            review_counts[record['reviewer_A']] = review_counts.get(record['reviewer_A'], 0) + 1
            review_counts[record['reviewer_B']] = review_counts.get(record['reviewer_B'], 0) + 1

        print(f"\nREVIEW DISTRIBUTION:")
        print(f"Authors who reviewed papers: {len(review_counts)}/{len(authors_data)}")
        if review_counts:
            max_reviews = max(review_counts.values())
            min_reviews = min(review_counts.values())
            avg_reviews = sum(review_counts.values()) / len(review_counts)
            print(f"Reviews per participating author: Min={min_reviews}, Max={max_reviews}, Avg={avg_reviews:.1f}")

        # Print priority distribution statistics
        priority_counts = {}
        for record in review_records:
            priority_counts[record['paper_priority']] = priority_counts.get(record['paper_priority'], 0) + 1

        print("\nPRIORITY DISTRIBUTION OF COMPLETED PAPERS:")
        for priority in sorted(priority_counts.keys()):
            percentage = (priority_counts[priority] / len(review_records)) * 100
            print(f"Priority {priority}: {priority_counts[priority]} papers ({percentage:.1f}%)")

        # Analyze service ratios and balances
        service_ratios = []
        balance_ratios = []  #track the balance ratios (offered/total)

        for author_id in range(len(authors_data)):
            offered = services_offered[author_id]
            received = services_received[author_id]
            total = offered + received

            if received > 0:
                ratio = offered / received
                service_ratios.append(ratio)

            if total > 0:
                balance = offered / total
                balance_ratios.append(balance)

        print(f"\nSERVICE METRICS:")

        if service_ratios:
            avg_ratio = sum(service_ratios) / len(service_ratios)
            print(f"- Average service ratio (offered/received): {avg_ratio:.2f} (ideal is 0.5)")

        if balance_ratios:
            avg_balance = sum(balance_ratios) / len(balance_ratios)
            print(f"- Average balance ratio (offered/total): {avg_balance:.2f}")
            print(f"- Authors with high contribution (>0.75): {sum(1 for r in balance_ratios if r > 0.75)}")
            print(f"- Authors with balanced contribution (0.4-0.75): {sum(1 for r in balance_ratios if 0.4 <= r <= 0.75)}")
            print(f"- Authors with low contribution (<0.4): {sum(1 for r in balance_ratios if r < 0.4)}")

        # Print top 5 longest reviews
        print("\nTOP 5 LONGEST REVIEW PROCESSES:")
        for i, record in enumerate(sorted(review_records, key=lambda x: x['total_review_time'], reverse=True)[:5], 1):
            print(f"{i}.{record['paper_subject']} paper (priority {record['paper_priority']}) - {record['total_review_time']} days total")
            print(f"(Assignment: {record['reviewer_assignment_time']} days, Review: {record['actual_review_time']} days, Quality: {record['average_review_quality']:.2f})")


main()