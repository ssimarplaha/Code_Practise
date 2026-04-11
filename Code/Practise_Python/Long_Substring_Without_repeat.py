class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        left = 0
        best = 0
        num = 0
        
        for right, ch in enumerate(s):
            if ch in last and last[ch] >= left:
                print (f"Here is the meaning of ch: {ch} and last[ch]: {last[ch]} ")
                left = last[ch] + 1
                
            last[ch] = right # So basically Over here I am storing the Character in the right index. Below is the example
            # so it will be like -> if a is at 0 position i will store it at index 0 of the dictionary ->
            # {'a': 0}
            
            best = max(best, right - left + 1)
            
        return best
        
def main():
    a = Solution().lengthOfLongestSubstring("aslkdjflsadkjfqpwoeirtuyzmxncbvaksldjfskldjfslkadjfhg")
    print(a)

if __name__ == "__main__":
    main()   