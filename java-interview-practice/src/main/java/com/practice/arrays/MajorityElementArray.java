package com.practice.arrays;

import java.util.*;
public class MajorityElementArray {
    public static void main(String args[]) {
     
     int arr[]={1,1,2,2,2,2,5,6,9,9,7};
     majorityElement(arr);
    }
    public static void majorityElement(int arr[])
    {
        HashMap<Integer,Integer> map = new HashMap<>();
        
        for(int i=0;i<arr.length;i++)
        {
            Integer n = map.get(arr[i]);
            
            if(map.containsKey(arr[i]))
            {
                map.put(arr[i],++n);
                
            }
            else
            {
                map.put(arr[i],1);
            }
        }
        System.out.println(map);
        for(Map.Entry<Integer,Integer> entry : map.entrySet())
        {
            if(entry.getValue()>map.size()/2)
            {
                System.out.println(entry.getKey());
            }
        }
    }
}