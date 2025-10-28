import os
from datetime import datetime, timedelta
import subprocess
import sys

# 7x5 pixel font for each letter (rotated to fit GitHub's grid)
# GitHub grid: 7 rows (days of week) x many columns (weeks)
# 0 = no commits, 1-4 = increasing green intensity
FONT = {
    'H': [
        [3, 3, 3, 3, 3, 3, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 3, 3, 3, 3, 3, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 3, 3, 3, 3, 3, 3]
    ],
    'E': [
        [3, 3, 3, 3, 3, 3, 3],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 3, 3, 3, 3, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 3, 3, 3, 3, 3, 3]
    ],
    'L': [
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0],
        [3, 3, 3, 3, 3, 3, 3]
    ],
    'O': [
        [0, 3, 3, 3, 3, 3, 0],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [0, 3, 3, 3, 3, 3, 0]
    ],
    'W': [
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 3, 0, 0, 3],
        [3, 0, 3, 0, 3, 0, 3],
        [3, 3, 0, 0, 0, 3, 3],
        [3, 0, 0, 0, 0, 0, 3]
    ],
    'R': [
        [3, 3, 3, 3, 3, 3, 0],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 3, 3, 3, 3, 3, 0],
        [3, 0, 0, 3, 0, 0, 0],
        [3, 0, 0, 0, 3, 0, 0],
        [3, 0, 0, 0, 0, 3, 3]
    ],
    'D': [
        [3, 3, 3, 3, 3, 0, 0],
        [3, 0, 0, 0, 0, 3, 0],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 0, 3],
        [3, 0, 0, 0, 0, 3, 0],
        [3, 3, 3, 3, 3, 0, 0]
    ],
    ' ': [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0]
    ]
}

def create_contribution_pattern(text, repo_path, start_weeks_ago=52):
    """
    Creates a GitHub contribution pattern for the given text.
    
    Args:
        text: The text to display (e.g., "HELLO WORLD")
        repo_path: Path where the git repository will be created
        start_weeks_ago: How many weeks ago to start the pattern (default: 52 for full year)
    """
    text = text.upper()
    
    # Create repository
    if not os.path.exists(repo_path):
        os.makedirs(repo_path)
    
    os.chdir(repo_path)
    
    if not os.path.exists('.git'):
        subprocess.run(['git', 'init'], capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'GitHub Art'], capture_output=True)
        subprocess.run(['git', 'config', 'user.email', 'art@github.com'], capture_output=True)
    
    # Calculate start date
    end_date = datetime.now()
    start_date = end_date - timedelta(weeks=start_weeks_ago)
    
    # Move to the most recent Sunday
    while start_date.weekday() != 6:  # 6 = Sunday
        start_date += timedelta(days=1)
    
    print(f"Creating pattern for: '{text}'")
    print(f"Start date: {start_date.strftime('%Y-%m-%d')}")
    print(f"End date: {end_date.strftime('%Y-%m-%d')}")
    print(f"\nGenerating commits...\n")
    
    # Process each letter
    week_offset = 0
    for char in text:
        if char not in FONT:
            char = ' '
        
        letter_pattern = FONT[char]
        
        # Each letter uses 7 columns (weeks)
        for col in range(7):
            current_week_start = start_date + timedelta(weeks=week_offset + col)
            
            # Process each day of the week (7 rows)
            for row in range(7):
                intensity = letter_pattern[col][row]
                
                if intensity > 0:
                    commit_date = current_week_start + timedelta(days=row)
                    
                    # Create multiple commits for intensity
                    for i in range(intensity):
                        # Add hours to spread commits across the day
                        commit_datetime = commit_date.replace(hour=9 + (i * 3), minute=0, second=0)
                        date_str = commit_datetime.strftime('%Y-%m-%d %H:%M:%S')
                        
                        # Create file change
                        with open('art.txt', 'a') as f:
                            f.write(f'{date_str}\n')
                        
                        # Commit with backdated timestamp
                        subprocess.run(['git', 'add', 'art.txt'], capture_output=True)
                        env = os.environ.copy()
                        env['GIT_AUTHOR_DATE'] = date_str
                        env['GIT_COMMITTER_DATE'] = date_str
                        subprocess.run(
                            ['git', 'commit', '-m', f'Art: {date_str}'],
                            env=env,
                            capture_output=True
                        )
        
        # Move to next letter (add 1 column space between letters)
        week_offset += 8
        print(f"✓ Completed letter: {char}")
    
    print(f"\n{'='*60}")
    print(f"✅ SUCCESS! Created {text} pattern in GitHub contributions")
    print(f"{'='*60}")
    print(f"\nRepository location: {os.path.abspath(repo_path)}")
    print(f"\n📋 Next Steps:")
    print(f"1. Create a NEW PUBLIC repository on GitHub")
    print(f"2. Add remote: git remote add origin <your-repo-url>")
    print(f"3. Push commits: git push -u origin main")
    print(f"4. Visit your GitHub profile to see the pattern!")
    print(f"\n💡 Tip: It may take a few minutes for GitHub to update.")

if __name__ == "__main__":
    # Configuration
    TEXT = "HELLO WORLD"
    REPO_PATH = "./github-art-hello-world"
    
    print(f"\n{'='*60}")
    print(f"  GitHub Contributions Art Generator")
    print(f"{'='*60}\n")
    
    try:
        create_contribution_pattern(TEXT, REPO_PATH)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
