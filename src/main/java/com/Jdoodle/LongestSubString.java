import java.util.*;
public class LongestSubString
{
    public static void main(String[] args)
   {
      String s="abcdab";
      
      HashSet<Character> set = new HashSet<>();
      
      String longestOverAll="";
      String longestTillNow="";
      for(int i=0;i<s.length();i++)
      {
          char c = s.charAt(i);
          if(set.contains(c))
          {
              longestTillNow="";
              set.clear();
          }
          
              set.add(c);
              longestTillNow += c; 
              
              if(longestTillNow.length()>longestOverAll.length())
              {
                  longestOverAll=longestTillNow;
              }
              
          
      }
     // System.out.println(longestTillNow);
      System.out.println(longestOverAll);
   }
}