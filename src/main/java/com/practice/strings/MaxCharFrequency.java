package com.practice.strings;

import java.util.*;
public class MaxCharFrequency
{
    public static void main(String[] args)
    {
        
        String s="welcomettttttttttojavaaaaa";
        
        Map<Character,Integer> map = new HashMap<>();
        
        for(int i=0;i<s.length();i++)
        {
            char c = s.charAt(i);
            Integer n = map.get(c);
           // map.put(c,getOrDefault(c,0)+1);
            if(map.containsKey(c)==true)
            {
                map.put(c,++n);
            }
            else
            {
                map.put(c,1);
            }
        }
        
           int mm=0;
        for(int i=0;i<s.length();i++)
        {
            if(mm<map.get(s.charAt(i)))
            {
                mm=map.get(s.charAt(i));
            }
            
        }
        System.out.println(mm);
        
     
        
        
        System.out.println(map);
        // int max=0;
        // for(Map.Entry<Character,Integer> entry : map.entrySet())
        // {
        //     max= Math.max(max,entry.getValue());
        // }
        
              //  System.out.println(max);

        }
    }
