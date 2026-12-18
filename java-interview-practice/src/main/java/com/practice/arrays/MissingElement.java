package com.practice.arrays;

import java.util.*;
public class MissingElement
{
    public static void main(String[] args)
    {
        int arr[]={1,9,5,4,3,4,3};
        
     List<Integer> list = missing(arr);
     System.out.println(list);
     
        
    }
    public static ArrayList<Integer> missing(int arr[])
    {
        int n = arr.length;
        Set<Integer> set = new HashSet<>();
        for(int i : arr)
        {
            set.add(i);
        }
           ArrayList<Integer> list = new ArrayList<>();

        for(int i=0;i<=9;i++)
        {
            if(set.contains(i))
            {
                
            }
            else
            {
              list.add(i);
            }
        }
        return list;
    }
}