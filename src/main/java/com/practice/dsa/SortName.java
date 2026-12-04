package com.practice.dsa;

public class SortName {

    public static void main(String[] args) {
        String[] names = {"John", "Alice", "Bob", "Eve", "Charlie"};
        sortNames(names);
        for (String name : names) {
            System.out.println(name);
        }
    }

    public static void sortNames(String[] names) {
      
        for(int i =0;i<names.length;i++)
        {
            for(int j = i+1;j<names.length;j++)
            {
                if(names[i].compareTo(names[j])>0)
                {
                    String temp = names[i];
                    names[i]=names[j];
                    names[j]=temp;
                }
                }
        }
        
        
    }
}