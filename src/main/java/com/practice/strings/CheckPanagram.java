package com.practice.strings;

import java.util.*;
public class CheckPanagram
{
    public static void main(String[] args)
   {
       String s="abcdefghijklmnoprstuvwzxysaq";
       s=s.toLowerCase();
       System.out.println(panagram(s));
       
 
   }
   public static boolean panagram(String s)
   {
             for(int i=0;i<s.length();i++)
       {
           if(s.length()<26)
           {
               return false;
            }
            else
            {
               for(char c ='a';c<='z';c++)
               {
                   if(s.indexOf(c)<0)
                   {
                        return false;
                   }
               }
            }
           
            
   }
    return true;
   
   }
   
}
    