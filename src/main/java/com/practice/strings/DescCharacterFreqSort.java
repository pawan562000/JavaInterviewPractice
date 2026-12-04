package com.practice.strings;

import java.util.*;
public class DescCharacterFreqSort {
    public static void main(String args[]) {
        
        String str = "ppawannnn";
        frequency(str);
    }
    public static void frequency(String str)
    {
        Map<Character,Integer> map = new HashMap<>();
        
        for(int i=0;i<str.length();i++)
        {
            
            char c = str.charAt(i);
            Integer n = map.get(c);
            if(map.containsKey(c))
            {
                map.put(c,++n);
            }
            else
            {
                map.put(c,1);
            }
        }
        System.out.println(map);
        
        Set<Map.Entry<Character,Integer>> set = map.entrySet();
        List<Map.Entry<Character,Integer>> list = new ArrayList<Map.Entry<Character,Integer>>(set);
        Collections.sort(list,new Comparator<Map.Entry<Character,Integer>>(){
            
            public int compare(Map.Entry<Character,Integer> o1,Map.Entry<Character,Integer> o2)
            {
                return o2.getValue().compareTo(o1.getValue());
            }
        });
        for(Map.Entry<Character,Integer> entry : list)
        {
            System.out.println(entry.getKey() + " " +entry.getValue());
        }
        
    }
}