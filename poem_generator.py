import openai
import os
import sys
import random

# --- NEW: Import your local wikiscript file ---
try:
    import wikiscript
except ModuleNotFoundError:
    print("---")
    print("Error: Could not find 'wikiscript.py'.")
    print("Please make sure 'wikiscript.py' is in the same directory as this script.")
    print("---")
    sys.exit(1)
except ImportError:
    print("---")
    print("Error: 'wikiscript.py' was found, but failed to import.")
    print("This might be because you are missing a required library.")
    print("Please run: pip install wikipedia-api")
    print("---")
    sys.exit(1)

def get_api_key():
    """Fetches the OpenAI API key from environment variables."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set.")
        print("Please set the variable before running the script.")
        sys.exit(1)
    return api_key

def read_corpus(filename="corpus.txt"):
    """Reads the corpus text from a specified file."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"\n---")
        print(f"Error: Could not find the file '{filename}'.")
        print("Please make sure the file is in the same directory as the script,")
        print("or that you've typed the full path correctly.")
        print("---")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        sys.exit(1)

def get_random_chunk(text, max_words=3000):
    """
    Extracts a random, contiguous chunk of text from a *local file* corpus
    to avoid exceeding token limits.
    (Note: wikiscript does this automatically)
    """
    words = text.split()
    total_words = len(words)

    if total_words <= max_words:
        print(f"Corpus is small enough ({total_words} words). Using all of it.")
        return text

    print(f"Corpus is too large ({total_words} words).")
    print(f"Selecting a random {max_words}-word chunk...")
    
    start_index = random.randint(0, total_words - max_words)
    random_word_list = words[start_index : start_index + max_words]
    
    return " ".join(random_word_list)

def generate_poem(corpus_text, num_lines, max_words_per_line=None):
    """
    Generates a poem using the OpenAI API based on the corpus and line count.
    """
    if max_words_per_line:
        print(f"\nGenerating a {num_lines}-line poem (max {max_words_per_line} words/line)...")
    else:
        print(f"\nGenerating a {num_lines}-line poem... (This may take a moment)")
    
    system_prompt = """
    You are a experimental and edgy poet. Your ONLY function is to create a poem by 
    selecting and arranging exact words, phrases, or sentences from a 
    provided text. Every poem will contain at least one mention of diarrhea and its symptoms.  The poem will be uncensored and contain a lot of profanity.
    
    
    The final output must be ONLY the poem and nothing else.
    """
    
    line_length_constraint = ""
    if max_words_per_line:
        line_length_constraint = f"Each line of the poem MUST be no more than {max_words_per_line} words long."

    user_prompt = f"""
    Using ONLY the text from the document provided below, write a poem 
    that is exactly {num_lines} lines long.
    
    {line_length_constraint}

    --- DOCUMENT START ---
    {corpus_text}
    --- DOCUMENT END ---

    Poem:
    """

    try:
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-4", 
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7, 
            max_tokens=500   
        )
        poem = response.choices[0].message.content.strip()
        return poem
        
    except openai.AuthenticationError:
        print("\n---\nError: Authentication failed. Your API key may be incorrect.\n---")
        sys.exit(1)
    except openai.RateLimitError:
        print("\n---\nError: You have hit your OpenAI API rate limit or quota.\n---")
        sys.exit(1)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        sys.exit(1)

# --- MODIFIED MAIN SCRIPT ---
if __name__ == "__main__":
    # 1. Check for API Key
    get_api_key()
    
    # 2. NEW: Choose the corpus source (Wiki or File)
    corpus_to_use = None
    source_description = ""
    
    while True:
        source_choice = input("Use Wikipedia for the corpus? (yes/no): ").strip().lower()
        
        if source_choice in ['y', 'yes']:
            # --- WIKIPEDIA PATH ---
            topic = input("Enter a Wikipedia topic: ")
            if not topic:
                print("No topic entered. Exiting.")
                sys.exit(1)
            
            print(f"\nSearching for '{topic}' on Wikipedia...")
            # Call the function from your other file
            # This function *already* returns a random chunk of 3000 words
            corpus_to_use = wikiscript.get_random_wiki_text(topic, max_words=3000)
            
            # Handle errors from wikiscript (e.g., page not found)
            if corpus_to_use.startswith("Error:"):
                print(f"\n---")
                print(corpus_to_use) # Print the specific error
                print("---")
                sys.exit(1)
            
            print(f"Successfully loaded and selected random text for '{topic}'.")
            source_description = f"(from Wikipedia topic: {topic})"
            break

        elif source_choice in ['n', 'no']:
            # --- LOCAL FILE PATH (Original behavior) ---
            filename_input = input("Enter the corpus filename (default: corpus.txt): ")
            corpus_filename = filename_input if filename_input else "corpus.txt"
            
            # This will exit if the file isn't found
            full_text = read_corpus(corpus_filename)
            print(f"Successfully loaded '{corpus_filename}'.")
            
            # Now, get the random chunk from the local file
            corpus_to_use = get_random_chunk(full_text, max_words=3000)
            source_description = f"(from local file: {corpus_filename})"
            break
            
        else:
            print("Invalid input. Please type 'yes' or 'no'.")
    
    # 3. Get the desired number of lines
    while True:
        try:
            line_count_str = input("How many lines long should the poem be? ")
            line_count = int(line_count_str)
            if line_count <= 0:
                print("Please enter a positive number.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a number.")

    # 4. Get max words per line (optional)
    max_words = None
    while True:
        try:
            max_words_str = input("Max words per line (Press Enter to skip): ")
            if not max_words_str:
                max_words = None
                break
            
            max_words = int(max_words_str)
            if max_words <= 0:
                print("Please enter a positive number.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    # 5. Generate the poem
    # This part works perfectly for both paths, as 'corpus_to_use'
    # is now filled with the text (from either the file or wiki)
    generated_poem = generate_poem(corpus_to_use, line_count, max_words)
    
    # 6. Print the final result
    print(f"\n--- Generated Poem {source_description} ---")
    print(generated_poem)
    print("-----------------------------------------------")